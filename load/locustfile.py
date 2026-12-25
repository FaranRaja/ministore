from locust import HttpUser, task, between
class Shopper(HttpUser):
    wait_time = between(0.5, 1.5)
    @task
    def home(self): self.client.get("/")
