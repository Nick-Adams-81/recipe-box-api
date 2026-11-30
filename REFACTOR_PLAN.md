## RESPONSIBILITIES LIST

- Creates/configures the Flask app  
- Loads config / secrets (env, DB path, secret key)  
- Establishes a DB connection  
- Defines HTTP routes  
- Checks JWT tokens / authentication  
- Applies authorization / ownership rules  
- Runs raw SQL queries  
- Defines helper functions (e.g., `recipe_to_dict`, maybe password hashing)  
- Runs `before_request` logic / middleware behavior  

## TOTAL RESPONSIBILITIES FOUND IN app.py: 9

## Target package layout (plan)

recipe-box/
  README.md
  REFACTOR_PLAN.md
  .env
  .env.example
  requirements.txt
  instance/
    recipes.db
  app/
    __init__.py
    auth.py
    recipes.py
    db.py
    config.py
    middleware.py

## Acceptance list (API behavior to preserve)
- POST /register with valid data returns a 201 and creates a new user
- POST /register with missing fields returns a 400 with error details
- POST /login with correct credentials returns a 200 and a JWT token
- POST /login with wrong password returns a 401
- POST /recipes unauthenticated returns a 401
- GET /recipes returns the same recipe list format as current API
- GET /recipes/<id>:
    returns a 200 and recipe JSON when allowed
    returns a 403 when forbidden
    returns a 404 when not found
- Non-owner/non-admin cannot access a private recipe (403)
- Admin user can access any recipe
    