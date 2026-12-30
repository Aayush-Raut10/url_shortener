import secrets
from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.responses import RedirectResponse
from app.schemas import LinkCreate, LinkOut
from app.models import User, ShortLink
from app.database import get_db
from app.security import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

link_router = APIRouter(tags=["short links"])


@link_router.post("/api/v1/links", response_model=LinkOut, status_code=status.HTTP_201_CREATED)
async def create_short_link(
    payload: LinkCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    code = secrets.token_urlsafe(8)[:6]
    new_short_link = ShortLink(
        short_code=code, 
        original_url= str(payload.original_url), 
        user_id= current_user.id
    )

    db.add(new_short_link)
    await db.commit()
    await db.refresh(new_short_link)

    return new_short_link


@link_router.get("/api/v1/links", response_model=list[LinkOut], status_code=status.HTTP_200_OK)
async def list_all_links(
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
) -> list[LinkOut]:
    
    result = await db.scalars(
        select(ShortLink).where(ShortLink.user_id == current_user.id)
    )

    return result.all()


@link_router.get("/{short_code}")
async def redirect_to_original_url(
    short_code: str, 
    db: AsyncSession = Depends(get_db)
):
    db_link = await db.scalar(
        select(ShortLink).where(
            ShortLink.short_code == short_code,
            ShortLink.is_active == True
        )
    )

    if db_link is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not Found")

    
    original_url = db_link.original_url

    await db.execute(
        update(ShortLink)
        .where(ShortLink.id == db_link.id)
        .values(clicks=ShortLink.clicks + 1)
    )

    await db.commit()
    
    return RedirectResponse(url=original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
