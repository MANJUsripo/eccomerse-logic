import ollama
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/stream")
async def stream_chat(user_query: str, current_user=Depends(get_current_user)):
    """
    Streams responses from your local Gwen 3:4b model.
    """
    async def generate():
        try:
            # Ensure 'gwen3:4b' is pulled in Ollama before running
            response = ollama.chat(
                model='gwen3:4b', 
                messages=[
                    {
                        'role': 'system', 
                        'content': 'You are a helpful E-STORE AI assistant. Provide concise and accurate answers.'
                    },
                    {'role': 'user', 'content': user_query}
                ],
                stream=True,
            )
            
            for chunk in response:
                if 'message' in chunk and 'content' in chunk['message']:
                    # Yield each word/token to the frontend live
                    yield chunk['message']['content']
                    
        except Exception as e:
            print(f"Ollama Error: {e}")
            yield "Sorry, I am having trouble connecting to my local brain (Ollama). Please make sure it is running."

    return StreamingResponse(generate(), media_type="text/plain")