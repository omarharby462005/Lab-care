from pydantic import BaseModel, Field


class ResultResponse(BaseModel):
    """
    Response schema for naturally responding to laboratory result inquiries and directing the user to Labcare customer service.
    """

    reply: str = Field(
        description="The conversational text response to send back to the user in polite Egyptian Arabic."
    )

    summary: str = Field(
        description="Updated concise summary of the conversation state."
    )