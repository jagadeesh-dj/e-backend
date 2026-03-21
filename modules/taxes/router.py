from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies import get_db
from modules.taxes import schemas, service as tax_service
from core.responses import success_response

router = APIRouter(prefix="/taxes", tags=["Taxes"])


@router.post("/zones", response_model=success_response)
async def create_zone(
    data: schemas.TaxZoneCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.create_zone(data)
    return success_response(data=result)


@router.get("/zones", response_model=success_response)
async def get_all_zones(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_all_zones(active_only)
    return success_response(data=result)


@router.get("/zones/{zone_id}", response_model=success_response)
async def get_zone(
    zone_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_zone(zone_id)
    return success_response(data=result)


@router.get("/zones/uid/{zone_uid}", response_model=success_response)
async def get_zone_by_uid(
    zone_uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_zone_by_uid(zone_uid)
    return success_response(data=result)


@router.put("/zones/{zone_id}", response_model=success_response)
async def update_zone(
    zone_id: int,
    data: schemas.TaxZoneUpdate,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.update_zone(zone_id, data)
    return success_response(data=result)


@router.delete("/zones/{zone_id}", response_model=success_response)
async def delete_zone(
    zone_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    await svc.delete_zone(zone_id)
    return success_response(message="Tax zone deleted successfully")


@router.post("/rates", response_model=success_response)
async def create_rate(
    data: schemas.TaxRateCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.create_rate(data)
    return success_response(data=result)


@router.get("/rates", response_model=success_response)
async def get_all_rates(
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_all_rates()
    return success_response(data=result)


@router.get("/zones/{zone_id}/rates", response_model=success_response)
async def get_rates_by_zone(
    zone_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_rates_by_zone(zone_id)
    return success_response(data=result)


@router.get("/rates/{rate_id}", response_model=success_response)
async def get_rate(
    rate_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_rate(rate_id)
    return success_response(data=result)


@router.get("/rates/uid/{rate_uid}", response_model=success_response)
async def get_rate_by_uid(
    rate_uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.get_rate_by_uid(rate_uid)
    return success_response(data=result)


@router.put("/rates/{rate_id}", response_model=success_response)
async def update_rate(
    rate_id: int,
    data: schemas.TaxRateUpdate,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.update_rate(rate_id, data)
    return success_response(data=result)


@router.delete("/rates/{rate_id}", response_model=success_response)
async def delete_rate(
    rate_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    await svc.delete_rate(rate_id)
    return success_response(message="Tax rate deleted successfully")


@router.post("/calculate", response_model=success_response)
async def calculate_tax(
    zone_id: int,
    amount: float,
    db: AsyncSession = Depends(get_db)
):
    svc = tax_service.TaxService(db)
    result = await svc.calculate_tax(zone_id, amount)
    return success_response(data=result)
