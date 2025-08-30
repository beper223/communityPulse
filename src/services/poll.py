from typing import List, Dict, Any, Union

from src.repositories import (
    PollRepository,
    CategoryRepository
)

from src.dto import (
    PollRequestDTO,
    PollUpdateRequestDTO,
    PollResponseDTO,
    ShortInfoPollResponseDTO,

    CategoryRequestDTO,
    CategoryResponseDTO,
    CategoryUpdateRequestDTO
)
from src.core.exceptions import (
    CustomBaseException,
    EntityNotFoundException,
    DatabaseException,
    PollNotFoundException,
    PollValidationException,
    PollCreationException,
    PollUpdateException,
    PollDeletionException,
    PollDatabaseException
)


class PollService:

    def __init__(self):
        self.poll_repository = PollRepository()

    def create_poll(self, data: Dict[str, Any]) -> Union[Dict, CustomBaseException]:
        try:
            poll_dto = PollRequestDTO(**data)

            poll_data = {
                'title': poll_dto.title,
                'description': poll_dto.description,
                'start_date': poll_dto.start_date,
                'end_date': poll_dto.end_date,
                'is_anonymous': poll_dto.is_anonymous,
                'is_active': poll_dto.is_active,
                'category_id': poll_dto.category_id
            }

            options_texts = [option.text for option in poll_dto.options]

            result = self.poll_repository.create_with_options(poll_data, options_texts)

            if isinstance(result, PollCreationException):
                return result

            poll_response = PollResponseDTO.model_validate(result)

            return poll_response.model_dump(mode='json')

        except Exception as e:
            return PollValidationException(f"Ошибка валидации: {str(e)}")

    def get_poll(self, poll_id: int) -> Union[Dict, CustomBaseException]:
        result = self.poll_repository.get_by_id(poll_id)

        # Обрабатываем все возможные типы исключений из репозитория
        if isinstance(result, EntityNotFoundException):
            return PollNotFoundException(result.message)

        if isinstance(result, DatabaseException):
            return PollDatabaseException(result.message)

        if isinstance(result, (PollNotFoundException, PollDatabaseException)):
            return result

        poll_response = PollResponseDTO.model_validate(result)

        return poll_response.model_dump(mode='json')

    def get_all_polls(self) -> Union[List[Dict], PollDatabaseException]:
        result = self.poll_repository.get_all()

        if isinstance(result, DatabaseException):
            return PollDatabaseException(result.message)

        polls_list = []
        for poll in result:
            poll_data = {
                'id': poll.id,
                'title': poll.title,
                'start_date': poll.start_date,
                'end_date': poll.end_date,
                'category_name': poll.category.name if poll.category else None
            }
            polls_list.append(ShortInfoPollResponseDTO.model_validate(poll_data).model_dump(mode='json'))

        return polls_list

    def update_poll(self, poll_id: int, data: Dict[str, Any]) -> Union[Dict, CustomBaseException]:
        try:
            poll_dto = PollUpdateRequestDTO(**data)

            update_data = poll_dto.model_dump(exclude_unset=True, exclude_none=True)

            if not update_data:
                return PollValidationException("Нет данных для обновления")

            result = self.poll_repository.update(poll_id, update_data)

            # Обрабатываем все возможные типы исключений из репозитория
            if isinstance(result, EntityNotFoundException):
                return PollNotFoundException(result.message)

            if isinstance(result, DatabaseException):
                return PollDatabaseException(result.message)

            if isinstance(result, (PollNotFoundException, PollUpdateException)):
                return result

            poll_response = PollResponseDTO.model_validate(result)

            return poll_response.model_dump(mode='json')

        except Exception as e:
            return PollValidationException(f"Ошибка валидации: {str(e)}")

    def delete_poll(self, poll_id: int) -> Union[bool, CustomBaseException]:
        result = self.poll_repository.delete(poll_id)

        # Обрабатываем все возможные типы исключений из репозитория
        if isinstance(result, EntityNotFoundException):
            return PollNotFoundException(result.message)

        if isinstance(result, DatabaseException):
            return PollDeletionException(result.message)

        if isinstance(result, (PollNotFoundException, PollDeletionException)):
            return result

        return result

class CategoryService:
    #category_repo = BaseRepository(Category)
    def __init__(self):
        self.category_repo = CategoryRepository()

    def create_category(self, data: dict[str, Any]):
        try:
            validated_data = CategoryRequestDTO(**data)
            category_data = validated_data.model_dump(exclude_unset=True, exclude_none=True)
            result = self.category_repo.create(category_data)

            response = CategoryResponseDTO.model_validate(result)

            return response.model_dump(mode='json')

        except Exception as e:
            return None, str(e)

    def get_all_categories(self):
        result = self.category_repo.get_all()

        category_list = [CategoryResponseDTO.model_validate(category).model_dump(mode='json')
                      for category in result]
        return category_list

    def get_category(self, category_id: int):
        result = self.category_repo.get_by_id(category_id)
        response = CategoryResponseDTO.model_validate(result)

        return response.model_dump(mode='json')

    def update_category(self, category_id: int, data: dict[str, Any]):
        try:
            validated_data = CategoryRequestDTO(**data)

            updated_data = validated_data.model_dump(
                exclude_unset=True,
                exclude_none=True
            )

            if not updated_data:
                return "No data to update"

            result = self.category_repo.update(
                category_id,
                updated_data
            )

            response = CategoryResponseDTO.model_validate(result)

            return response.model_dump(mode='json')

        except Exception as e:
            return None, str(e)

    def delete_category(self, category_id: int):
        return self.category_repo.delete(category_id)