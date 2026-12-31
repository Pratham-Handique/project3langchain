from fastapi import APIRouter
from services import prompt_generator,chain
from services.langchainv1 import agent,tool

router=APIRouter()
@router.get("/getPrompt")
def getPrompt():
    return prompt_generator.testPromptTemplate()

@router.get("/sequentialChainV3")
def testChain():
    # return chain.sequentialChainV3()
    # return agent.response()
    return tool.response()