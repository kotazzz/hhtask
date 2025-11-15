from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "resources" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(50) NOT NULL UNIQUE,
    "description" TEXT,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "roles" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "name" VARCHAR(50) NOT NULL UNIQUE,
    "description" TEXT,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "permissions" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "actions" INT NOT NULL,
    "resource_id" INT NOT NULL REFERENCES "resources" ("id") ON DELETE CASCADE,
    "role_id" INT NOT NULL REFERENCES "roles" ("id") ON DELETE CASCADE,
    CONSTRAINT "uid_permissions_role_id_c2cdba" UNIQUE ("role_id", "resource_id")
);
CREATE TABLE IF NOT EXISTS "users" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "username" VARCHAR(50) NOT NULL UNIQUE,
    "email" VARCHAR(100) NOT NULL UNIQUE,
    "hashed_password" VARCHAR(255) NOT NULL,
    "token_version" INT NOT NULL DEFAULT 0,
    "is_active" BOOL NOT NULL DEFAULT True,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "role_id" INT NOT NULL REFERENCES "roles" ("id") ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS "idx_users_usernam_266d85" ON "users" ("username");
CREATE INDEX IF NOT EXISTS "idx_users_email_133a6f" ON "users" ("email");
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" SERIAL NOT NULL PRIMARY KEY,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSONB NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztml1v2jAUhv8KylUndVPH2m3aHTC6sbUwtXSbVlWRSVyImtiZ7bRFE/99tknixDisdE"
    "CB+qrN8TmJz+Ov95D8cSLsw5C++gZJFFAaYOR8qP1xEIgg/8fQul9zQByrNmFgYBBK9zj3"
    "k3YwoIwAj/GmaxBSyE0+pB4JYjZ9EErCUBixxx0DNFSmBAW/E+gyPIRsBAlvuLx0COaP4Y"
    "0EUpwQDzpXV/wqQD68h1S4iMv4xr0OYOiX8gh8ESftLhvH0tZB7Fg6ih4MXA+HSYSUczxm"
    "I4xy7wAxYR1CBAlgUNyekUSkJHqcAsiynPZeuUy7WIjx4TVIQlZA8EAuHkfLmfLeUJngUD"
    "zlZf314bvD92/eHr7nLrInueXdZJqeyn0aKAl0+85EtgMGph4So+LmESiSdQGb5feRt7Ag"
    "gmaI5UgNpp+Gvsr+0dFmIOexzQwKrppkS6LLc/B7KBynAzcHZb9z2j7vN06/iUwiSn+HEl"
    "Gj3xYtdWkda9a9ty+EHfMlMl0++U1qPzr9zzVxWfvV67YlQUzZkMgnKr/+L0f0CSQMuwjf"
    "ucAvzLHMmoHhnmpgk9h/5MCWI+3APunApp1X48p322z3feBuV4j495a3IcO3lF1PQcvOE3"
    "ehY0KLerbw+KG8IDgV8ZygCXFyfWM8ZjNhUwZ4jAkMhugrHEuOHd4jgDxo4JbKtLP0NpvH"
    "b5LNgcyqdjMC7nLBVpwaPD2eFGQywVbjvNX42HaMy3YZ5Aq32mJ65R3JTFBMwwHwbu4A8d"
    "3SfBQtuI41S+472xTVI90CEBhKBiIT0W8dsKG6KMKvri2y5FZQWdgqYrVVhPw7Q641AsSM"
    "LvPX4PEuP2Z9rpxeBO7dEKIhG/HLo4M5qL43zlqfG2d7RweaQOymLXXZVD5gi92agdiH9x"
    "XzTwt7FMuU1Pq3OqMSb//sl0R4Bm3vtPHzRUmIn/S6nzL3AuTWSa+pwbUF7k7UQbbA3dGB"
    "lZ2fUc7VGkZNAO23yPIMaKbBx1/PYAgq9kjjj5+bN9ZV6nCyUj2HQ7OWS0uQOTqOe1gNZz"
    "Wc1XBWw1kNZ496q+F2fWCthnu8histBwrJf3K44LfYMgKrVLESh0HFZpiqVWw+FlbFbpOK"
    "FcO2qJItxlg1K9pgBIJwEYR5wDbye33wEIDcq5KgbCsjHAE64vokBpTeYWJYzdUwDaHLwb"
    "oGSVMCWz86egBY7lUJVraVwTJ8A5F7y3dnY61VuUnOxK3v1fTBU++XhXOFuuJ7kFvDBtnE"
    "OIQAVRwxxTiN3IAHrgpdvvCXXag2e72TkphudvRK9OK02ebrXk5O7hRM37POMrXl6U5UMb"
    "Y83dGBnamz7BdN9oum9X3R9DTf4zQgCbyRY6h905b9edUvUD62/N2wRbk/p/ytlMXV1Ua1"
    "In7OVYZYGgtATN23E+BK6l/+RAaRQTh9Oe91K9SwCtFAXiCe4KUfeGy/FgaUXW0m1jkURd"
    "bz34vpr8A01SNu0DQdyes8XiZ/ARWncDo="
)
