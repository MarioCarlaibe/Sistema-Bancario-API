class HttpError(Exception):
    status_code = 500


class HttpBadRequestError(HttpError):
    status_code = 400


class HttpNotFoundError(HttpError):
    status_code = 404


class HttpConflictError(HttpError):
    status_code = 409


class HttpUnprocessableEntityError(HttpError):
    status_code = 422
