from flask import jsonify, request
from http import HTTPStatus

from src.services.poll import CategoryService
from src.core.exceptions import (
    PollNotFoundException,
    PollValidationException,
    PollCreationException,
    PollUpdateException,
    PollDeletionException,
    PollDatabaseException,
    CustomBaseException
)


class CategoryController:

    def __init__(self):
        self.service = CategoryService()

    def create_category(self):
        data = request.get_json()
        result = self.service.create_category(data)

        return jsonify({
            'status': 'success',
            'message': 'Category created successfully',
            'data': result
        }), HTTPStatus.CREATED

    def get_categories(self):
        result = self.service.get_all_categories()
        return jsonify({
            'status': 'success',
            'data': result,
            'count': len(result)
        }), HTTPStatus.OK

    def get_category(self, cat_id: int):
        result = self.service.get_category(cat_id)
        return jsonify({
            'status': 'success',
            'data': result
        }), HTTPStatus.OK

    def update_category(self, cat_id: int):
        data = request.get_json()
        result = self.service.update_category(cat_id, data)
        return jsonify({
            'status': 'success',
            'message': 'Category updated successfully',
            'data': result
        }), HTTPStatus.OK

    def delete_category(self, cat_id: int):
        result = self.service.delete_category(cat_id)
        return jsonify({
            'status': 'success',
            'message': 'Category deleted successfully'
        }), HTTPStatus.OK