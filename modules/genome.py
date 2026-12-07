import numpy as np
from numpy.typing import NDArray
from typing import TypedDict, Literal, cast
from xml.dom.minidom import getDOMImplementation, Document, Element
import copy


# Type define
class ParamSpec(TypedDict):
    scale: float
    ind: int


GeneAarray = NDArray[np.float64]  # 1D Array (gene_length, )
GenomeArray = NDArray[np.float64]  # 2D Array (gene_count, gene_length, )
GeneDict = TypedDict(
    "GeneDict",
    {
        "link-shape": float,
        "link-length": float,
        "link-radius": float,
        "link-recurrence": float,
        "link-mass": float,
        "joint-type": float,
        "joint-parent": float,
        "joint-axis-xyz": float,
        "joint-origin-roll": float,
        "joint-origin-pitch": float,
        "joint-origin-yaw": float,
        "joint-origin-x": float,
        "joint-origin-y": float,
        "joint-origin-z": float,
        "control-waveform": float,
        "control-amp": float,
        "control-freq": float,
    },
)
GeneSpec = dict[str, ParamSpec]


class URDFLink:
    def __init__(
        self,
        name: str,
        parent_name: str | None,
        recur: int,
        link_shape: float,
        link_length: float,
        link_radius: float,
        link_mass: float,
        joint_type: float,
        joint_axis_xyz: float,
        joint_origin_rpy: tuple[float, float, float],
        joint_origin_xyz: tuple[float, float, float],
        control_waveform: float,
        control_amp: float,
        control_freq: float,
    ) -> None:
        self.name = name
        self.parent_name = parent_name
        self.recur = recur

        # Link
        self.link_shape = link_shape
        self.link_length = link_length
        self.link_radius = link_radius
        self.link_mass = link_mass

        # Joint
        self.joint_type = joint_type
        self.joint_axis_xyz = joint_axis_xyz
        self.joint_origin_roll = joint_origin_rpy[0]
        self.joint_origin_pitch = joint_origin_rpy[1]
        self.joint_origin_yaw = joint_origin_rpy[2]
        self.joint_origin_x = joint_origin_xyz[0]
        self.joint_origin_y = joint_origin_xyz[1]
        self.joint_origin_z = joint_origin_xyz[2]

        # Control
        self.control_waveform = control_waveform
        self.control_amp = control_amp
        self.control_freq = control_freq

        # default parameters
        self.sibling_index = 1

    def to_link_element(self, a_dom: Document | None = None) -> Element:
        if a_dom is None:
            dom_impl = getDOMImplementation()
            a_dom = dom_impl.createDocument(None, "robot", None)

        # Create tags for visual
        link_tag = a_dom.createElement("link")
        link_tag.setAttribute("name", self.name)
        visual_tag = a_dom.createElement("visual")
        geometry_tag = a_dom.createElement("geometry")
        cylinder_tag = a_dom.createElement("cylinder")
        cylinder_tag.setAttribute("length", str(self.link_length))
        cylinder_tag.setAttribute("radius", str(self.link_radius))
        geometry_tag.appendChild(cylinder_tag)
        visual_tag.appendChild(geometry_tag)

        # Copy tags from visual for collision
        collision_tag = a_dom.createElement("collision")
        geom_tag_copy = geometry_tag.cloneNode(True)
        collision_tag.appendChild(geom_tag_copy)  # type: ignore

        # Create tags for inertial
        inertial_tag = a_dom.createElement("inertial")
        mass_tag = a_dom.createElement("mass")
        mass = np.pi * (self.link_radius**2) * self.link_length  # mass by Volume
        mass_tag.setAttribute("value", str(mass))
        # mass_tag.setAttribute("value", str(self.link_mass))
        inertia_tag = a_dom.createElement("inertia")
        inertia_tag.setAttribute("ixx", "0.03")
        inertia_tag.setAttribute("iyy", "0.03")
        inertia_tag.setAttribute("izz", "0.03")
        inertia_tag.setAttribute("ixy", "0")
        inertia_tag.setAttribute("ixz", "0")
        inertia_tag.setAttribute("iyz", "0")
        inertial_tag.appendChild(mass_tag)
        inertial_tag.appendChild(inertia_tag)

        # Overall append
        link_tag.appendChild(visual_tag)
        link_tag.appendChild(collision_tag)
        link_tag.appendChild(inertial_tag)

        return link_tag

    def to_joint_element(self, a_dom: Document | None = None) -> Element:
        if a_dom is None:
            dom_impl = getDOMImplementation()
            a_dom = dom_impl.createDocument(None, "robot", None)

        """
        <joint name="base_to_sub2" type="revolute">
            <parent link="base_link" />
            <child link="sub2_link" />
            <axis xyz="1 0 0" />
            <limit effort="10" upper="0" lower="10" velocity="1" />
            <origin rpy="0 0 0" xyz="0 0.5 0" />
        </joint>
        """
        joint_tag = a_dom.createElement("joint")
        joint_name = f"{self.name}_to_{self.parent_name}"
        joint_tag.setAttribute("name", joint_name)
        joint_type = "revolute" if self.joint_type >= 0.5 else "fixed"
        joint_tag.setAttribute("type", joint_type)

        parent_tag = a_dom.createElement("parent")
        parent_tag.setAttribute("link", self.parent_name)  # type: ignore

        child_tag = a_dom.createElement("child")
        child_tag.setAttribute("link", self.name)

        axis_tag = a_dom.createElement("axis")
        if self.joint_axis_xyz <= 0.33:
            axis_attr = "1 0 0"
        elif self.joint_axis_xyz > 0.66:
            axis_attr = "0 0 1"
        else:
            axis_attr = "0 1 0"
        axis_tag.setAttribute("xyz", axis_attr)

        limit_tag = a_dom.createElement("limit")
        limit_tag.setAttribute("effort", "1")
        limit_tag.setAttribute("upper", "0")
        limit_tag.setAttribute("lower", "0")
        limit_tag.setAttribute("velocity", "1")

        origin_tag = a_dom.createElement("origin")
        rpy = f"{self.joint_origin_roll * self.sibling_index} {self.joint_origin_pitch} {self.joint_origin_yaw}"
        origin_tag.setAttribute("rpy", rpy)
        xyz = f"{self.joint_origin_x} {self.joint_origin_y} {self.joint_origin_z}"
        origin_tag.setAttribute("xyz", xyz)

        # Overall append
        joint_tag.appendChild(parent_tag)
        joint_tag.appendChild(child_tag)
        joint_tag.appendChild(axis_tag)
        joint_tag.appendChild(limit_tag)
        joint_tag.appendChild(origin_tag)

        return joint_tag

    def __repr__(self) -> str:
        return f"{self.name}"


class Genome:
    @staticmethod
    def get_random_gene(
        length: int, rng: np.random.Generator | None = None
    ) -> GeneAarray:
        if rng is None:
            rng = np.random.default_rng()

        return rng.random(length)

    @staticmethod
    def get_random_genome(
        gene_length: int, gene_count: int, rng: np.random.Generator | None = None
    ) -> GenomeArray:
        if rng is None:
            rng = np.random.default_rng()

        return np.array(
            [Genome.get_random_gene(gene_length, rng) for _ in range(gene_count)]
        )

    @staticmethod
    def get_gene_spec() -> GeneSpec:
        spec_def = {
            "link-shape": {"scale": 1},
            "link-length": {"scale": 1},
            "link-radius": {"scale": 1},
            "link-recurrence": {"scale": 4},
            "link-mass": {"scale": 1},
            "joint-type": {"scale": 1},
            "joint-parent": {"scale": 1},
            "joint-axis-xyz": {"scale": 1},
            "joint-origin-roll": {"scale": np.pi * 2},
            "joint-origin-pitch": {"scale": np.pi * 2},
            "joint-origin-yaw": {"scale": np.pi * 2},
            "joint-origin-x": {"scale": 1},
            "joint-origin-y": {"scale": 1},
            "joint-origin-z": {"scale": 1},
            "control-waveform": {"scale": 1},
            "control-amp": {"scale": 0.25},
            "control-freq": {"scale": 1},
        }

        # Automately add "ind" attribute
        ind = 0
        for keys in spec_def.keys():
            spec_def[keys]["ind"] = ind
            ind += 1

        return spec_def

    @staticmethod
    def gene_to_dict(gene: GeneAarray, spec: GeneSpec | None = None) -> GeneDict:
        if spec is None:
            spec = Genome.get_gene_spec()

        g_dict = {}

        for key in spec.keys():
            i = spec[key]["ind"]
            scale = spec[key]["scale"]

            g_dict[key] = gene[i] * scale

        return cast(GeneDict, g_dict)

    @staticmethod
    def genome_to_dicts(
        genome: GenomeArray, spec: GeneSpec | None = None
    ) -> list[GeneDict]:
        if spec is None:
            spec = Genome.get_gene_spec()

        g_dicts = []

        for gene in genome:
            g_dicts.append(Genome.gene_to_dict(gene, spec))

        return g_dicts

    @staticmethod
    def to_URDFLinks(genome_dicts: list[GeneDict]) -> list[URDFLink]:
        links = []

        for gene_dict in genome_dicts:
            name = str(len(links))

            if len(links) == 0:
                parent_name = None
            else:
                parent_index = int(np.floor(gene_dict["joint-parent"] * len(links)))
                parent_name = str(parent_index)

            recur = max(1, int(np.ceil(gene_dict["link-recurrence"])))

            link = URDFLink(
                name,
                parent_name,
                recur,
                gene_dict["link-shape"],
                gene_dict["link-length"],
                gene_dict["link-radius"],
                gene_dict["link-mass"],
                gene_dict["joint-type"],
                gene_dict["joint-axis-xyz"],
                (
                    gene_dict["joint-origin-roll"],
                    gene_dict["joint-origin-pitch"],
                    gene_dict["joint-origin-yaw"],
                ),
                (
                    gene_dict["joint-origin-x"],
                    gene_dict["joint-origin-y"],
                    gene_dict["joint-origin-z"],
                ),
                gene_dict["control-waveform"],
                gene_dict["control-amp"],
                gene_dict["control-freq"],
            )
            links.append(link)

        return links

    @staticmethod
    def expand_URDFLinks(
        root_link: URDFLink,
        links: list[URDFLink],
        expanded_links: list | None = None,
        parent_name: str | None = None,
        sibling_index: int = 1,
    ) -> list[URDFLink]:
        # Initialize at the first time
        if expanded_links is None:
            expanded_links = []

        # Change names and insert to the result list
        root_copy = copy.copy(root_link)
        root_copy.name += f"_{len(expanded_links)}"
        root_copy.parent_name = parent_name
        root_copy.sibling_index = sibling_index
        expanded_links.append(root_copy)

        # Recursive through children
        children = [l for l in links if l.parent_name == root_link.name]
        for c in children:
            sibling_idx = 1
            for _ in range(c.recur):
                Genome.expand_URDFLinks(
                    c, links, expanded_links, root_copy.name, sibling_idx
                )
                sibling_idx += 1

        return expanded_links

    @staticmethod
    def crossover(
        g1: GenomeArray, g2: GenomeArray, rng: np.random.Generator | None = None
    ) -> GenomeArray:
        if rng is None:
            rng = np.random.default_rng()

        crossover_point = int(np.floor(len(g1) * rng.random()))
        if crossover_point == 0:
            return copy.deepcopy(g2)
        if crossover_point == len(g1) - 1:
            return copy.deepcopy(g1)
        if crossover_point > len(g2):
            crossover_point = len(g2) - 1

        g = np.concatenate((g1[0:crossover_point], g2[crossover_point:]))
        return g

    @staticmethod
    def point_mutate(
        genome: GenomeArray,
        rate: float,
        amount: float,
        rng: np.random.Generator | None = None,
    ) -> GenomeArray:
        if rng is None:
            rng = np.random.default_rng()

        new_genome = copy.deepcopy(genome)
        for gene in new_genome:
            if rng.random() < rate:
                index = rng.integers(0, len(gene))
                value = (rng.random() - 0.5) * amount

                gene[index] = gene[index] + value

        return new_genome

    @staticmethod
    def shrink_mutate(
        genome: GenomeArray, rate: float, rng: np.random.Generator | None = None
    ) -> GenomeArray:
        if rng is None:
            rng = np.random.default_rng()

        new_genome = copy.deepcopy(genome)
        if len(new_genome) == 1:
            return new_genome
        if rng.random() < rate:
            index = rng.integers(0, len(genome))
            new_genome = np.delete(genome, index, 0)

        return new_genome  # type: ignore

    @staticmethod
    def grow_mutate(
        genome: GenomeArray, rate: float, rng: np.random.Generator | None = None
    ) -> GenomeArray:
        if rng is None:
            rng = np.random.default_rng()

        new_genome = copy.deepcopy(genome)
        if rng.random() < rate:
            new_gene = Genome.get_random_gene(len(genome[0]), rng)
            new_genome = np.append(genome, [new_gene], axis=0)  # type: ignore

        return new_genome  # type: ignore
