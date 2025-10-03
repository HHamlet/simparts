from typing import List, Optional
from fastapi import APIRouter, Depends, status, Request, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps import get_async_db, get_current_active_admin, get_current_user
from app.models.user import UserModel
from app.schemas.part import Part, PartCreate, PartUpdate
from app.schemas.pagination import Paginate, pagination_param
from app.crud import part, manufacturer, warehouses


html_router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@html_router.get("/", response_class=HTMLResponse)
async def list_parts_page(request: Request, paginate: Paginate = Depends(pagination_param),
                          db: AsyncSession = Depends(get_async_db),
                          current_user: UserModel = Depends(get_current_user),
                          short_name: Optional[str] = None, part_number: Optional[str] = None,
                          t_part: Optional[str] = None,):
    parts = []
    if short_name:
        parts = await part.get_part_by_name(paginate=paginate, s_name=short_name, db=db)
        return templates.TemplateResponse("parts/list.html", {"request": request,
                                                              "parts": parts,
                                                              "current_user": current_user, })
    elif part_number:
        parts = await part.get_part_by_pn(paginate=paginate, part_pn=part_number, db=db)
        return templates.TemplateResponse("parts/list.html", {"request": request,
                                                              "parts": parts,
                                                              "current_user": current_user, })
    elif t_part:
        parts = await part.get_part_by_tag(paginate=paginate, tag_part=t_part, db=db)
        return templates.TemplateResponse("parts/list.html", {"request": request,
                                                              "parts": parts,
                                                              "current_user": current_user, })
    else:
        result = await part.get_all_parts(paginate=paginate, db=db)

        return templates.TemplateResponse("parts/list.html", {"request": request,
                                                              "parts": result["items"],
                                                              "page": result["page"],
                                                              "limit": result["per_page"],
                                                              "total": result["total"],
                                                              "current_user": current_user, })


@html_router.get("/add_new", response_class=HTMLResponse)
async def part_create_page(request: Request, db: AsyncSession = Depends(get_async_db),
                           current_user: UserModel = Depends(get_current_active_admin)):

    manufacturers = await manufacturer.get_all_manufacturers(db=db)
    warehouse = await warehouses.get_all_warehouses(db=db)

    return templates.TemplateResponse("parts/form.html", {"request": request,
                                                          "part": None,
                                                          "part_id": None,
                                                          "manufacturers": manufacturers,
                                                          "warehouses": warehouse,
                                                          "current_user": current_user})


@html_router.post("/add_new", response_model=Part, status_code=status.HTTP_201_CREATED)
async def html_part_crate(request: Request, db: AsyncSession = Depends(get_async_db),
                          current_user: UserModel = Depends(get_current_active_admin),
                          short_name: str = Form(...),
                          part_number: str = Form(...),
                          qty_in_stock: int = Form(...),
                          description: Optional[str] = Form(""),
                          link: Optional[str] = Form(...),
                          image_url: Optional[str] = Form(...),
                          manufacturers_id: Optional[List[int]] = Form(...),
                          warehouse_id: int = Form(...), ):

    part_in = PartCreate(shortname=short_name,
                         part_number=part_number,
                         qty_in_stock=qty_in_stock,
                         description=description,
                         link=link,
                         image=image_url,
                         manufacturer_id=manufacturers_id,
                         warehouse_id=warehouse_id,)

    await part.create_part(part_in=part_in, db=db, current_user=current_user)
    return RedirectResponse(url="/parts", status_code=302)


@html_router.get("/{part_id}/edit", response_class=HTMLResponse)
async def part_edit_page(request: Request, part_id: int,
                         db: AsyncSession = Depends(get_async_db),
                         current_user: UserModel = Depends(get_current_user)):
    part_data = await part.get_part_by_id(part_id, db=db)
    manufacturers = await manufacturer.get_all_manufacturers(db=db)
    warehouse = await warehouses.get_all_warehouses(db=db)

    if not part_data:
        raise HTTPException(status_code=404, detail="Part not found")

    return templates.TemplateResponse("parts/form.html", {"request": request,
                                                          "part_id": part_id,
                                                          "part": part_data,
                                                          "manufacturers": manufacturers,
                                                          "warehouses": warehouse,

                                                          "current_user": current_user})


@html_router.post("/{part_id}/edit")
async def update_part_from_form(request: Request, part_id: int,
                                db: AsyncSession = Depends(get_async_db),
                                current_user: UserModel = Depends(get_current_active_admin),
                                short_name: Optional[str] = Form(...),
                                part_number: Optional[str] = Form(...),
                                description: Optional[str] = Form(""),
                                image_url: Optional[str] = Form(...),
                                link: Optional[str] = Form(...),
                                manufacturers_id: Optional[List[int]] = Form(...),
                                cars_id: Optional[List[int]] = Form(...),
                                warehouse_id: Optional[int] = Form(...),):

    part_in = PartUpdate(shortname=short_name,
                         part_number=part_number,
                         description=description,
                         image=image_url,
                         link=link,
                         manufacturers_id=manufacturers_id,
                         warehouse_id=warehouse_id,)

    await part.update_part(part_id=part_id, part_in=part_in, db=db, current_user=current_user)
    return RedirectResponse(url=f"/parts/{part_id}", status_code=302)


@html_router.post("/{part_id}/delete")
async def delete_part_from_form(request: Request, part_id: int,
                                db: AsyncSession = Depends(get_async_db),
                                current_user: UserModel = Depends(get_current_active_admin)):

    await part.delete_part(part_id=part_id, db=db, current_user=current_user)
    return RedirectResponse(url="/parts", status_code=302)


@html_router.get("/{part_id}", response_class=HTMLResponse)
async def part_detail_page(request: Request, part_id: int,
                           db: AsyncSession = Depends(get_async_db),
                           current_user: UserModel = Depends(get_current_user)):
    part_model = await part.get_part_by_id(part_id=part_id, db=db)

    if not part_model:
        raise HTTPException(status_code=404, detail="Part not found")

    return templates.TemplateResponse("parts/detail.html", {"request": request,
                                                            "part": part_model,
                                                            "current_user": current_user, })


