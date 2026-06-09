from rag_service import RAGService

PLAN_QUESTIONS = [
    "What are the key tools and systems a new {role} on the {team} team needs access to?",
    "What onboarding documentation should a new {role} read first?",
    "What are the main projects and repositories the {team} team works on?",
    "What Jira boards or projects does the {team} team use?",
    "What is the deployment and release process for the {team} team?",
    "Who are the key contacts and stakeholders for a new {role} joining {team}?",
    "What are the coding standards and contribution guidelines for {team}?",
    "What meetings and ceremonies should a new {role} attend in week one?",
]


class OnboardingPlanGenerator:
    def __init__(self, rag_service: RAGService):
        self.rag = rag_service

    def generate(self, role: str, team: str, name: str = "New Employee") -> str:
        sections = []
        sections.append(f"# Onboarding Plan for {name}\n**Role:** {role}  |  **Team:** {team}\n")

        for template in PLAN_QUESTIONS:
            question = template.format(role=role, team=team)
            answer, _ = self.rag.query(question=question, role=role, team=team)
            heading = question.replace(f" a new {role}", "").replace(f" the {team} team", "").strip("?").title()
            sections.append(f"## {heading}\n{answer}\n")

        return "\n".join(sections)
