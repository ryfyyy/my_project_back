from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, async_session, async_sessionmaker
from my_project.models import Article, UserRole
from my_project.schemas import ArticleCreate, StatusResponce, User, UserCreate, UserResponce, Pet, PetResponce
from my_project.services import ArticleService, UserService


router = APIRouter()


def get_user_service(request: Request):
    return request.app.state.user_service

def get_article_service(request: Request):
    return request.app.state.article_service

type UserServiceDep = Annotated[UserService, Depends(get_user_service)]

type ArticleServiceDep = Annotated[ArticleService, Depends(get_article_service)]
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

@router.post("/users/{user_id}/articles", status_code = status.HTTP_201_CREATED)
async def create_article(
    user_id: int,
    body: ArticleCreate, 
    session: SessionDep,
    service: ArticleServiceDep):
        await service.create(user_id, body, session)
    

@router.get('/users/{user_id}/articles')
async def get_all_articles(user_id: int, session: SessionDep, service: ArticleServiceDep):
    return await service.get_by_user(user_id, session)