from fastapi import HTTPException

from my_project.models import Article, User, UserRole

from my_project.repositories import UserRepository
from my_project.schemas import ArticleCreate, ArticleResponse, UserCreate
from sqlalchemy.ext.asyncio import AsyncSession

class UserService:
    def __init__(self, user_repository: UserRepository): 
        self.__user_repository = user_repository

    async def signup(self, user: UserCreate, session: AsyncSession):
        all_rep =  await self.__user_repository.get_all(session)
        emails = [u.email for u in all_rep] 
        if len(all_rep) == 0:
            role = UserRole.ADMIN            
        else:
            role = UserRole.USER 

        model = User(
            # id = 0, 
            login = user.login,                
            name = user.name, 
            role = role,
            email = user.email,
            password = user.password,
        )
        if model.email not in emails:
            await self.__user_repository.save(model, session)
            return model
        else:
            raise HTTPException(409)

    async def get_by_id(self, id:int, session:AsyncSession):
        model = await self.__user_repository.get_by_id(id, session)
        if model is None:
            raise HTTPException(404)
        return model
        
    async def get_all(self, session:AsyncSession): 
        return await self.__user_repository.get_all(session)

    async def get_by_role(self, role: UserRole, session:AsyncSession):
        return await self.__user_repository.get_by_role(role, session)

class ArticleService:
    def __init__(self, user_repository: UserRepository):
        self.__user_repository = user_repository

    async def create(self, user_id: int, body: ArticleCreate, session: AsyncSession):
        user_exists = await self.__user_repository.exist_by_id(user_id, session)
        if not user_exists:
            raise HTTPException(404)
        model = Article(
            title=body.title,
            content=body.content,
            author_id=user_id,
        )
        session.add(model)
        await session.commit()
        return model

    async def get_by_user(self, user_id:int, session: AsyncSession):
        user_exists = await self.__user_repository.exist_by_id(user_id, session)
        if not user_exists:
            raise HTTPException(404)

        user = await self.__user_repository.get_by_id(user_id, session)
        articles: list[Article] = await user.awaitable_attrs.articles
        return [
            ArticleResponse(
                id = a.id,
                title = a.title,
                content = a.content,
            )
            for a in articles
        ]
        