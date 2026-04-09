import ollama
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from app.api.deps import get_current_user

router = APIRouter()

@router.get("/stream")
async def stream_chat(user_query: str, current_user=Depends(get_current_user)):
    async def generate():
        try:
            # 🎯 Matches your 'ollama list' exactly
            response = ollama.chat(
                model='qwen3:4b', 
                messages=[
                    {'role': 'system', 'content': 'You are a helpful assistant for E-STORE.'},
                    {'role': 'user', 'content': user_query}
                ],
                stream=True,
            )
            
            for chunk in response:
                if 'message' in chunk and 'content' in chunk['message']:
                    yield chunk['message']['content']
                    
        except Exception as e:
            print(f"Ollama Error: {e}")
            yield "I cannot reach Ollama. Please ensure the Ollama app is open on your Mac."

    return StreamingResponse(generate(), media_type="text/plain")