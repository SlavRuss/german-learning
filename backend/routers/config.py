from fastapi import APIRouter, Depends, HTTPException
from backend.routers.auth import get_current_user
from backend.config.ai_config import get_all_configs, set_ai_mode

router = APIRouter(prefix="/api/config", tags=["config"])

@router.get("/ai")
async def get_ai_config(current_user=Depends(get_current_user)):
    return get_all_configs()

@router.post("/ai/{component}/{mode}")
async def set_ai_config(component: str, mode: str, current_user=Depends(get_current_user)):
    if component not in ["lessons", "words", "translator", "blitz"]:
        raise HTTPException(status_code=400, detail="Invalid component")
    if mode not in ["fallback", "online", "offline"]:
        raise HTTPException(status_code=400, detail="Invalid mode")
    
    if set_ai_mode(component, mode):
        return {"status": "success", "component": component, "mode": mode}
    raise HTTPException(status_code=500, detail="Failed to update config")