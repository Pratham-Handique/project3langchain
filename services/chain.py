from langchain_classic.chains import LLMChain
from langchain_classic.chains.sequential import SequentialChain
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_classic.chains import SimpleSequentialChain
from services.gemini_llm import model, promptTemplate


#normal chain
def chainFunction():
    # chain = LLMChain(llm=model,prompt=prompt_generator.testPromptTemplateforChain())
    # response =chain.invoke({"animal1":"lion","animal2":"tiger"})["text"]
    prompt = ChatPromptTemplate.from_messages([
        ("system", "give the response in 1 line."),
        ("human", "What is the difference between a {animal1} and {animal2}?"),
    ])

    chain = prompt | model
    response = chain.invoke({"animal1": "lion", "animal2": "tiger"}).text.strip()
    return response

#sequential chain
def sequentialChainFunc():
    prompt1 = PromptTemplate.from_template(
        "which state in india has the animal {animalName}"
    )
    prompt1Chain =LLMChain(llm=model,prompt=prompt1)

    prompt2 = PromptTemplate.from_template(
        "Based on this information: {input}, "
        "which wildlife park is famous in that state?"
    )
    prompt2Chain=LLMChain(llm=model,prompt=prompt2)
    chain = SimpleSequentialChain(chains=[prompt1Chain,prompt2Chain])
    response=chain.run("rhino")
    return response

def sequentialChainV2():
    # First prompt: Two inputs
    prompt1 = PromptTemplate.from_template(
        "Compare {animal1} and {animal2}."
    )

    chain1 = LLMChain(
        llm=model,
        prompt=prompt1,
        output_key="comparison"
    )

    # Second prompt: One input
    prompt2 = PromptTemplate.from_template(
        "Summarize this comparison in 2 lines: {comparison}"
    )

    chain2 = LLMChain(
        llm=model,
        prompt=prompt2,
        output_key="summary"
    )

    # Sequential chain
    chain = SequentialChain(
        chains=[chain1, chain2],
        input_variables=["animal1", "animal2"],
        output_variables=["summary"],
        verbose=True
    )

    response = chain.invoke({
        "animal1": "lion",
        "animal2": "tiger"
    })

    return response["summary"]

