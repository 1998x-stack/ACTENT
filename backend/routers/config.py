"""Config router — API key management."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from config import settings
from routers.auth import get_current_user

router = APIRouter(prefix="/api/config", tags=["config"])


class ApiKeyRequest(BaseModel):
    key: str


class ModelRequest(BaseModel):
    model: str


@router.post("/apikey")
async def set_api_key(body: ApiKeyRequest, user=Depends(get_current_user)):
    raise HTTPException(403, "全局配置仅限服务端管理")


@router.post("/test-connection")
async def test_connection(user=Depends(get_current_user)):
    raise HTTPException(403, "全局配置仅限服务端管理")


@router.post("/model")
async def set_model(body: ModelRequest, user=Depends(get_current_user)):
    raise HTTPException(403, "全局配置仅限服务端管理")


@router.get("/apikey-status")
async def api_key_status(user=Depends(get_current_user)):
    return {"configured": bool(settings.deepseek_api_key), "model": settings.deepseek_default_model}
