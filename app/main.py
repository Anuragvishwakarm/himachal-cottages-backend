from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.auth import router as auth_router
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.routes.root import router as root_router
from app.routes.villas import router as villas_router
from app.routes.villa_image import router as villa_images_router
from app.routes.location import router as locations_router
from app.routes.nearby_places import router as nearby_places_router
from app.routes.enquiries import router as enquiries_router
from app.routes.site_visits import router as site_visits_router
from app.routes.dashboard import router as dashboard_router
from app.routes.amenities import router as amenities_router
from app.routes.floor_plans import router as floor_plans_router
from app.routes.settings import router as settings_router
from app.routes.public_villas import (router as public_villas_router,)
from app.routes.public_locations import (router as public_locations_router,)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
)
app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        settings.ADMIN_URL,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"],
    
)


app.include_router(
    dashboard_router,
    prefix="/api/v1/dashboard",
    tags=["Admin Dashboard"],
)

app.include_router(root_router)
app.include_router(
    villas_router,
    prefix="/api/v1/villas",
    tags=["Villas"],
)
app.include_router(
    villa_images_router,
    prefix="/api/v1/villa-images",
    tags=["Villa Images"],
)
app.include_router(
    locations_router,
    prefix="/api/v1/locations",
    tags=["Locations"],
)
app.include_router(
    nearby_places_router,
    prefix="/api/v1/nearby-places",
    tags=["Nearby Places"],
)
app.include_router(
    enquiries_router,
    prefix="/api/v1/enquiries",
    tags=["Enquiries"],
)
app.include_router(
    site_visits_router,
    prefix="/api/v1/site-visits",
    tags=["Site Visits"],
)
app.include_router(
    amenities_router,
    prefix="/api/v1/amenities",
    tags=["Amenities"],
)
app.include_router(
    floor_plans_router,
    prefix="/api/v1/floor-plans",
    tags=["Floor Plans"],
)
app.include_router(
    settings_router,
    prefix="/api/v1/settings",
    tags=["Settings"],
)
app.include_router(
    public_villas_router,
    prefix="/api/v1/public/villas",
    tags=["Public Villas"],
)
app.include_router(
    public_locations_router,
    prefix="/api/v1/public/locations",
    tags=["Public Locations"],
)