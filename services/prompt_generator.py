from langchain_core.prompts import PromptTemplate

def testPromptTemplate():
    response = ((PromptTemplate.from_template(
        "what the difference between a {animal1} and {animal2}"))
                .format(animal1="lion", animal2="tiger"))
    return response