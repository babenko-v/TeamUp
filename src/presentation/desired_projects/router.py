from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, status, HTTPException
from dishka.integrations.fastapi import FromDishka, DishkaRoute

from application.desired_projects.dto import (
    DesiredProjectDTO,
    DesiredProjectCreateDTO,
    DesiredProjectUpdateDTO,
)
from application.desired_projects.services import DesiredProjectService

from domain.user.model import User as DomainUser

router = APIRouter(prefix="/desired_projects",
                   tags=["Desired projects"],
                   route_class=DishkaRoute)

# =========================================================================
# CRUD OPERATIONS
# =========================================================================

@router.get("/all_desired_projects", response_model=List[DesiredProjectDTO])
async def get_all_desired_projects(
    desired_project_service: FromDishka[DesiredProjectService]
):
    return await desired_project_service.get_all_desired_projects()

@router.get("/{desired_project_id}", response_model=Optional[DesiredProjectDTO])
async def get_desired_project_by_id(
    desired_project_id: uuid.UUID,
    desired_project_service: FromDishka[DesiredProjectService]
):
    return await desired_project_service.get_desired_project_by_id(desired_project_id)

@router.get("/", response_model=Optional[List[DesiredProjectDTO]])
async def get_desired_projects_by_user(
    current_user: FromDishka[DomainUser],
    desired_project_service: FromDishka[DesiredProjectService]
):
    return await desired_project_service.get_desired_projects_by_user(current_user.id)

@router.post("/", response_model=DesiredProjectDTO, status_code=status.HTTP_201_CREATED)
async def create_desired_project(
    desired_project_data: DesiredProjectCreateDTO,
    current_user: FromDishka[DomainUser],
    desired_project_service: FromDishka[DesiredProjectService],
):
    new_desired_project = await desired_project_service.create_desired_project(current_user, desired_project_data)

    return new_desired_project

@router.patch("/{desired_project_id}", response_model=Optional[DesiredProjectDTO])
async def update_desired_project(
    desired_project_id: uuid.UUID,
    update_data: DesiredProjectUpdateDTO,
    current_user: FromDishka[DomainUser],
    desired_project_service: FromDishka[DesiredProjectService]
):
    return await desired_project_service.update_desired_project(current_user, desired_project_id, update_data)

@router.delete("/{desired_project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_desired_project(
    desired_project_id: uuid.UUID,
    current_user: FromDishka[DomainUser],
    desired_project_service: FromDishka[DesiredProjectService]
):
    await desired_project_service.delete_desired_project(desired_project_id, current_user)