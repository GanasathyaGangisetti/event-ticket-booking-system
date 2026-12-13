
const API_BASE_URL = "http://127.0.0.1:8000";

export async function getEvents() {
  const response = await fetch(`${API_BASE_URL}/api/events/`);

  if (!response.ok) {
    throw new Error("Failed to fetch events");
  }

  return response.json();
}
