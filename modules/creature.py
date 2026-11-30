from modules.genome import Genome, URDFLink
from xml.dom.minidom import getDOMImplementation


class Creature:
    def __init__(self, gene_count: int) -> None:
        self.spec = Genome.get_gene_spec()
        self.args_num = len(self.spec)
        self.dna = Genome.get_random_genome(self.args_num, gene_count)
        self.flat_links = None
        self.expanded_links = None

    def get_flat_links(self, retrieve_again: bool = False) -> list[URDFLink]:
        if (self.flat_links is not None) and (not retrieve_again):
            return self.flat_links

        genome_dicts = Genome.genome_to_dicts(self.dna, self.spec)
        self.flat_links = Genome.to_URDFLinks(genome_dicts)

        return self.flat_links

    def get_expanded_links(self, retrieve_again: bool = False) -> list[URDFLink]:
        if (self.expanded_links is not None) and (not retrieve_again):
            return self.expanded_links

        flat_links = self.get_flat_links()
        self.expanded_links = Genome.expand_URDFLinks(flat_links[0], flat_links)

        return self.expanded_links

    def to_xml(self) -> str:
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

        return robot_tag.toprettyxml()
