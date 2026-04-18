from deps_event_relay import constants


class TestHealthcheck:
    endpoint = constants.BASE_API_PREFIX

    def test_healthcheck_endpoint_return_200(self, client):
        response = client.get(f"{self.endpoint}/healthcheck")
        assert response.status_code == 200
