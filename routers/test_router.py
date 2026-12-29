from fastapi import APIRouter
from services import prompt_generator,chain

router=APIRouter()
@router.get("/getPrompt")
def getPrompt():
    return prompt_generator.testPromptTemplate()

@router.get("/testChain")
def testChain():
    return chain.sequentialChainFunc()