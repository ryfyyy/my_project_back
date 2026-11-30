from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, async_session, async_sessionmaker
from my_project.models import UserRole
from my_project.schemas import StatusResponce, User, UserCreate, UserResponce, Pet, PetResponce, PetCreate
from my_project.services import UserService, PetService


router = APIRouter()

def get_user_service(request: Request):
    return request.app.state.user_service

type UserServiceDep = Annotated[UserService, Depends(get_user_service)]


def get_pet_service(request: Request):
    return request.app.state.pet_service


type PetServiceDep = Annotated[PetService, Depends(get_pet_service)]

async def get_session(request:Request):
    session: async_sessionmaker[AsyncSession] = request.app.state.session
    async with session.begin() as sess:
        yield sess

type SessionDep = Annotated[AsyncSession, Depends(get_session)]

# @router.post('/pet_signup', status_code = 201)
# def pet_signup(pet: Pet):
#     global PETS
#     if pet.pet_id in PETS:
#         raise HTTPException(409)
#     PETS[pet.pet_id] = pet


# @router.get('/pets/all_pets')
# def get_all_pets():
#     return PETS

# @router.get('/pets/{pet_id}')
# def get_pet(pet_id:int):
#     if pet_id not in PETS:
#             raise HTTPException(404)
#     pet =  PETS[pet_id]
#     return PetResponce(
#         name = pet.name,
#         age = pet.age,
#         breed = pet.breed
#     )

@router.get("/status")
def get_status():
    return StatusResponce(status='ok')

@router.post('/signup', status_code = 201)
async def signup(user: UserCreate, user_service:UserServiceDep, session: SessionDep):
    await user_service.signup(user, session)

@router.get("/users/all") #, response_model=list[UserResponce]
async def get_all(user_service:UserServiceDep, session: SessionDep):
    users = await user_service.get_all(session)
    return users

@router.get("/users/admins")
async def get_admins(user_service:UserServiceDep, session: SessionDep):
    users = await user_service.get_by_role(UserRole.ADMIN, session)
    return users

@router.get("/users/{id}")
async def get_user_by_id(id:int, user_service:UserServiceDep, session: SessionDep):
    user = await user_service.get_by_id(id, session)
    return UserResponce(
        name = user.name,
        email = user.email,
        role = user.role
    )

@router.post('/pets', status_code=201)
async def create_pet(pet: PetCreate, pet_service: PetServiceDep, session: SessionDep):
    await pet_service.create_pet(pet, session)

@router.get('/pets/all')
async def get_all_pets(pet_service: PetServiceDep, session: SessionDep):
    pets = await pet_service.get_all(session)
    return pets

@router.get('/pets/{pet_id}')
async def get_pet(pet_id: int, pet_service: PetServiceDep, session: SessionDep):
    pet = await pet_service.get_by_id(pet_id, session)
    return PetResponce(
        id=pet.id,
        name=pet.name,
        age=pet.age,
        breed=pet.breed,
        owner_id=pet.owner_id
    )
