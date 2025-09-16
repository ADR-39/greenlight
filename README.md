# Greenlight Python API

This project is an initial port of the "Greenlight" application from the "Let's Go Further" book, originally written in Go, to Python. It serves as a backend API.

**Key Differences from the Original Go Implementation:**

*   **Dependency Injection:** Uses the `dependency_injector` library for managing application dependencies, replacing the global application context pattern found in the original Go version. 
*   **PostgreSQL Driver:** Employs `psycopg2` for PostgreSQL interaction, a widely used and performant Python driver.
*   **Data Modeling and Validation:** Leverages `pydantic` for data models, validation, and serialization, providing concise and type-safe data handling.
*   **Built-in HTTP Server:** Utilizes Python's built-in `http.server` module for handling HTTP requests, minimizing external dependencies.
*   **Routing:** Uses `http_router` for request routing.

