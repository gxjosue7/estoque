from rest_framework import viewsets


class CrudSemPatchViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "put", "delete", "head", "options"]
