import numpy as np
from numpy.typing import NDArray
from typing import TypedDict, Literal, cast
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

    def __repr__(self) -> str:
        return f"{self.name}"


class Genome:
    @staticmethod
    def get_random_gene(length: int) -> GeneAarray:
        return np.random.random(length)

    @staticmethod
    def get_random_genome(gene_length: int, gene_count: int) -> GenomeArray:
        return np.array(
            [Genome.get_random_gene(gene_length) for _ in range(gene_count)]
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
    ) -> list[URDFLink]:
        # Initialize at the first time
        if expanded_links is None:
            expanded_links = []

        # Change names and insert to the result list
        root_copy = copy.copy(root_link)
        root_copy.name += f"_{len(expanded_links)}"
        root_copy.parent_name = parent_name
        expanded_links.append(root_copy)

        # Recursive through children
        children = [l for l in links if l.parent_name == root_link.name]
        for c in children:
            for _ in range(c.recur):
                Genome.expand_URDFLinks(c, links, expanded_links, root_copy.name)

        return expanded_links
