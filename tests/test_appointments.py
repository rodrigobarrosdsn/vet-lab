URL = "/appointments"


def test_create_appointment_when_range_inverted(client) -> None:
    response = client.post(
        URL,
        json={
            "vet_id": 1,
            "pet_id": 1,
            "starts_at": "2027-01-04T11:00:00-03:00",
            "ends_at": "2027-01-04T10:00:00-03:00",
        },
    )

    assert response.status_code == 422
