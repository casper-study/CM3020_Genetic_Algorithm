from modules.genome import Genome, URDFLink, GenomeArray
from xml.dom.minidom import getDOMImplementation
from enum import Enum
import numpy as np


class MotorType(Enum):
    PULSE = 1
    SINE = 2


class Motor:
    def __init__(self, waveform: float, amp: float, freq: float) -> None:
        self.waveform = MotorType.PULSE if waveform <= 0.5 else MotorType.SINE
        self.amp = amp
        self.freq = freq
        self.phase = 0

    def get_output(self) -> float:
        self.phase = (self.phase + self.freq) % (np.pi * 2)

        if self.waveform == MotorType.PULSE:
            output = self.amp if self.phase < np.pi else 0.0
        elif self.waveform == MotorType.SINE:
            output = np.sin(self.phase) * self.amp
        else:
            raise ValueError("Unsupport waveform")

        return output


class Creature:
    def __init__(
        self,
        gene_count: int,
        dna: GenomeArray | None = None,
        rng: np.random.Generator | None = None,
    ) -> None:
        if rng is None:
            self.rng = np.random.default_rng()
        else:
            self.rng = rng

        self.spec = Genome.get_gene_spec()
        self.args_num = len(self.spec)
        if dna is None:
            self.dna = Genome.get_random_genome(self.args_num, gene_count, self.rng)
        else:
            self.dna = dna
        self.flat_links = None
        self.expanded_links = None
        self.motors = None
        self.start_position = None
        self.last_position = None
        self.path_length = 0

        self.get_flat_links()
        self.get_expanded_links()

    def set_dna(self, dna: GenomeArray):
        raise NotImplementedError

    def get_flat_links(self, retrieve_again: bool = False) -> list[URDFLink]:
        """
        Decode the Genome into a list of URDFLinks without applying link recurrence.
        Note that this function will directly return the value of self.flat_links if it is not None.

        Args:
            retrieve_again: An option that re-construct the links from Genome

        Return:
            A list of URDFLink objects
        """

        if (self.flat_links is not None) and (not retrieve_again):
            return self.flat_links

        genome_dicts = Genome.genome_to_dicts(self.dna, self.spec)
        self.flat_links = Genome.to_URDFLinks(genome_dicts)

        return self.flat_links

    def get_expanded_links(self, retrieve_again: bool = False) -> list[URDFLink]:
        """
        Expand flat_links from the root link based on each link's recur count.
        Note that this function will directly return the value of self.expanded_links if it is not None.

        Args:
            retrieve_again: An option that re-construct the links from Genome

        Return:
            A list of URDFLink objects
        """
        if (self.expanded_links is not None) and (not retrieve_again):
            return self.expanded_links

        flat_links = self.get_flat_links(retrieve_again)
        self.expanded_links = Genome.expand_URDFLinks(flat_links[0], flat_links)

        return self.expanded_links

    def to_urdf(self, path: str) -> str:
        """
        Convert expaned_links into a urdf file.

        Args:
            path: File path to save the generated URDF

        Return:
            The content of urdf without the XML declaration.
        """

        expanded_links = self.expanded_links
        if expanded_links is None:
            expanded_links = self.get_expanded_links()

        dom_impl = getDOMImplementation()
        a_dom = dom_impl.createDocument(None, "robot", None)

        robot_tag = a_dom.createElement("robot")
        robot_tag.setAttribute("name", "bot")

        # Append link tags
        for link in expanded_links:
            robot_tag.appendChild(link.to_link_element(a_dom))

        # Append joint tags
        first = True
        for link in expanded_links:
            # Skip root node
            if first:
                first = False
                continue
            robot_tag.appendChild(link.to_joint_element(a_dom))

        xml_str = robot_tag.toprettyxml()
        with open(path, "w", encoding="utf-8") as f:
            f.write(f'<?xml version="1.0"?>\n{xml_str}')

        return xml_str

    def get_motors(self) -> list[Motor]:
        """
        Establish motors based on the configuration of each link excluding the root link.

        Return:
            A list of Motor objects
        """

        if self.expanded_links is None:
            self.get_expanded_links()
            assert self.expanded_links is not None
        if self.motors is not None:
            return self.motors

        self.motors = []
        for i in range(1, len(self.expanded_links)):
            l = self.expanded_links[i]

            m = Motor(l.control_waveform, l.control_amp, l.control_freq)
            self.motors.append(m)

        return self.motors

    def update_position(self, posistion: list[float]) -> None:
        """
        Based on the last_position calculate path length and update current position in self.last_position.
        When first time update, the position will also be saved in self.start_position.

        Args:
            position: A list of float corresponding to x, y, and z
        """
        if self.last_position is not None:
            p1 = np.array(self.last_position)
            p2 = np.array(posistion)
            self.path_length += np.linalg.norm(p1 - p2)

        if self.start_position is None:
            self.start_position = posistion
        
        self.last_position = posistion

    def get_distance_travelled(self) -> float:
        """
        Based on the start and end position store inside, calculate the distance.
        """
        
        p1 = np.array(self.start_position)
        p2 = np.array(self.last_position)

        return np.linalg.norm(p1 - p2)
