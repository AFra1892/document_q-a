1. What is the difference between a path parameter and a query parameter?

A path parameter is part of the URL path itself and usually identifies one specific resource, like /items/42. It's required. A query parameter comes after the ? as key=value pairs, like /items?skip=0&limit=10. It's usually optional and used for filtering, sorting, or pagination. In FastAPI, a function parameter whose name matches a {name} in the path is a path parameter, and any other function parameter is a query parameter. Giving it a default value makes it optional.

2. What does FastAPI do with type hints?

It uses them to:

Validate incoming data. If item_id: int receives "abc", FastAPI returns a 422 error automatically.
Convert data to the right type. The string "5" in the URL becomes the integer 5.
Parse request bodies into Pydantic models.
Generate documentation, since the types become the API schema (OpenAPI).
Improve editor support with autocomplete and error checking.

3. Where do the auto-generated docs live?

/docs for Swagger UI (interactive, you can test endpoints there)
/redoc for ReDoc (an alternative, read-only view)
/openapi.json for the raw OpenAPI schema that powers both

The FastAPI docs show it as one way to start a brand-new project, and uv init awesome-project --bare is that command. You already set up your project with venv and pip, so you don't need it.

The OpenAPI schema is what powers the two interactive documentation systems included.
so it is recommended to use the entrypoint in pyproject.toml

While building an API, the "path" is the main way to separate "concerns" and "resources".

In the HTTP protocol, you can communicate to each path using one (or more) of these "methods".

