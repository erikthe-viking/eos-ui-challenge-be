import pytest


@pytest.fixture
async def docs(client):
    return (await client.get("/openapi.json")).json()


def test_list_documents_the_total_header(docs):
    ok = docs["paths"]["/api/jobs"]["get"]["responses"]["200"]
    assert ok["headers"]["X-Total-Count"]["schema"] == {"type": "integer"}
    assert "content" in ok  # the normal body schema is still there


@pytest.mark.parametrize("path, method, code", [
    ("/api/jobs/{job_id}", "get", "404"),
    ("/api/jobs/{job_id}/status", "patch", "404"),
    ("/api/jobs/{job_id}/status", "patch", "409"),
])
def test_errors_document_their_body(docs, path, method, code):
    content = docs["paths"][path][method]["responses"][code]["content"]
    assert content["application/json"]["schema"] == {"$ref": "#/components/schemas/ErrorResponse"}


async def test_documented_examples_work(client, docs):
    schemas = docs["components"]["schemas"]
    created = await client.post("/api/jobs", json=schemas["JobCreate"]["examples"][0])
    assert created.status_code == 201
    updated = await client.patch(
        f"{created.headers['Location']}/status", json=schemas["JobStatusUpdate"]["examples"][0]
    )
    assert updated.status_code == 200
