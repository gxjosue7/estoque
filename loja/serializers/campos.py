from rest_framework import serializers


class InteiroEstrito(serializers.IntegerField):
    default_error_messages = {
        "required": "O campo é obrigatório.",
        "null": "O campo não pode ser nulo.",
        "invalid": "O campo deve ser um número inteiro.",
        "min_value": "O valor deve ser maior ou igual a {min_value}.",
    }

    def to_internal_value(self, data):
        if isinstance(data, bool) or not isinstance(data, int):
            self.fail("invalid")
        return super().to_internal_value(data)


class TextoEstrito(serializers.CharField):
    default_error_messages = {
        "required": "O campo é obrigatório.",
        "null": "O campo não pode ser nulo.",
        "blank": "O campo não pode ser vazio.",
        "invalid": "O campo deve ser uma string.",
        "min_length": "O campo deve ter no mínimo {min_length} caracteres.",
        "max_length": "O campo deve ter no máximo {max_length} caracteres.",
    }

    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)
