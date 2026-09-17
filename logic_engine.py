# logic_engine.py

class KnowledgeBase:
    """A Knowledge Base for storing facts and rules with forward chaining inference."""
    
    def __init__(self):
        # Attributes
        self.facts = set()  # To store unique string facts (e.g., "TargetVisible")
        self.rules = []     # To store rules as Tuples: ([list_of_premises], "conclusion_string")
    
    def tell_fact(self, fact_string):
        """Add a fact to the knowledge base."""
        self.facts.add(fact_string)
    
    def tell_rule(self, premise_list, conclusion_string):
        """Add a rule to the knowledge base."""
        self.rules.append((premise_list, conclusion_string))
    
    def clear_facts(self):
        """Empty the facts set."""
        self.facts.clear()
    
    def forward_chain(self):
        """
        Data-Driven Forward Chaining algorithm.
        Continues to iterate over rules until a full pass results in no new facts being deduced.
        """
        new_facts_added = True
        
        while new_facts_added == True:
            new_facts_added = False
            
            for premises, conclusion in self.rules:
                if conclusion not in self.facts:
                    # Modus Ponens Check
                    if all(premise in self.facts for premise in premises):
                        self.facts.add(conclusion)
                        new_facts_added = True
