
import { useEffect, useState } from "react";

const API_URL = "http://127.0.0.1:8000";

const emptyForm = {
  event_code: "",
  name: "",
  venue: "",
  category: "",
  event_datetime: "",
  ticket_price: "",
  available_seats: "",
};

function AdminDashboard() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [seatInputs, setSeatInputs] = useState({});
  const [activeSection, setActiveSection] = useState("dashboard");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const token = localStorage.getItem("access_token");

  const getHeaders = () => ({
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  });

  // Load upcoming events
  const loadEvents = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/api/events/`);

      if (!response.ok) {
        throw new Error("Unable to load events.");
      }

      const data = await response.json();
      setEvents(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvents();
  }, []);

  // Navigate between dashboard sections
  const openSection = (section) => {
    setActiveSection(section);
    setMessage("");
    setError("");
  };

  const goToDashboard = () => {
    setActiveSection("dashboard");
    setEditingId(null);
    setForm(emptyForm);
    setMessage("");
    setError("");
  };

  // Handle form changes
  const handleChange = (e) => {
    const { name, value } = e.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  // Create or update event
  const handleSubmit = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    const eventData = {
      event_code: form.event_code.trim(),
      name: form.name.trim(),
      venue: form.venue.trim(),
      category: form.category.trim(),
      event_datetime: form.event_datetime,
      ticket_price: Number(form.ticket_price),
      available_seats: Number(form.available_seats),
    };

    if (
      !eventData.event_code ||
      !eventData.name ||
      !eventData.venue ||
      !eventData.category ||
      !eventData.event_datetime ||
      !Number.isFinite(eventData.ticket_price) ||
      eventData.ticket_price < 0 ||
      !Number.isInteger(eventData.available_seats) ||
      eventData.available_seats < 0
    ) {
      setError("Please enter valid event details.");
      return;
    }

    const isEditing = editingId !== null;

    const url = isEditing
      ? `${API_URL}/api/events/${editingId}`
      : `${API_URL}/api/events/`;

    setSaving(true);

    try {
      const response = await fetch(url, {
        method: isEditing ? "PUT" : "POST",
        headers: getHeaders(),
        body: JSON.stringify(eventData),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to save event."
        );
      }

      setMessage(
        isEditing
          ? "Event updated successfully!"
          : "Event created successfully!"
      );

      setForm(emptyForm);
      setEditingId(null);

      await loadEvents();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  // Load event details for editing
  const handleEdit = (event) => {
    setEditingId(event.id);

    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_datetime: event.event_datetime.slice(0, 16),
      ticket_price: String(event.ticket_price),
      available_seats: String(event.available_seats),
    });

    setMessage("");
    setError("");
    setActiveSection("create");

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  // Add seats
  const handleAddSeats = async (eventId) => {
    setMessage("");
    setError("");

    const seats = Number(seatInputs[eventId]);

    if (!Number.isInteger(seats) || seats <= 0) {
      setError("Enter a positive whole number of seats.");
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/api/events/${eventId}/add-seats?seats=${seats}`,
        {
          method: "POST",
          headers: getHeaders(),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to add seats."
        );
      }

      setMessage(`${seats} seats added successfully!`);

      setSeatInputs((previous) => ({
        ...previous,
        [eventId]: "",
      }));

      await loadEvents();
    } catch (err) {
      setError(err.message);
    }
  };

  // Delete event
  const handleDelete = async (eventId) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this event?"
    );

    if (!confirmed) return;

    setMessage("");
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/api/events/${eventId}`,
        {
          method: "DELETE",
          headers: getHeaders(),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to delete event."
        );
      }

      setMessage("Event deleted successfully!");
      await loadEvents();
    } catch (err) {
      setError(err.message);
    }
  };

  // Reusable event cards
  const renderEventCards = (action) => {
    if (loading) {
      return <p>Loading events...</p>;
    }

    if (events.length === 0) {
      return <p>No upcoming events found.</p>;
    }

    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {events.map((event) => (
          <div
            key={event.id}
            className="bg-white rounded-xl shadow-md border p-5"
          >
            <p className="text-sm text-indigo-600 font-semibold">
              {event.event_code}
            </p>

            <h3 className="text-xl font-bold mt-2">
              {event.name}
            </h3>

            <p className="text-gray-600 mt-2">
              {event.venue}
            </p>

            <p className="text-sm text-gray-500 mt-1">
              {event.category}
            </p>

            <p className="text-sm mt-3">
              {new Date(event.event_datetime).toLocaleString()}
            </p>

            <div className="flex justify-between mt-4">
              <span className="font-semibold">
                ₹{event.ticket_price}
              </span>

              <span className="text-green-600">
                {event.available_seats} seats
              </span>
            </div>

            {action === "edit" && (
              <button
                onClick={() => handleEdit(event)}
                className="w-full mt-5 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700"
              >
                Edit Event
              </button>
            )}

            {action === "seats" && (
              <div className="flex gap-2 mt-5">
                <input
                  type="number"
                  min="1"
                  step="1"
                  placeholder="Seats to add"
                  value={seatInputs[event.id] ?? ""}
                  onChange={(e) =>
                    setSeatInputs((previous) => ({
                      ...previous,
                      [event.id]: e.target.value,
                    }))
                  }
                  className="w-full border rounded-lg p-2"
                />

                <button
                  onClick={() => handleAddSeats(event.id)}
                  className="bg-green-600 text-white px-4 rounded-lg hover:bg-green-700"
                >
                  Add
                </button>
              </div>
            )}

            {action === "delete" && (
              <button
                onClick={() => handleDelete(event.id)}
                className="w-full mt-5 bg-red-600 text-white py-2 rounded-lg hover:bg-red-700"
              >
                Delete Event
              </button>
            )}
          </div>
        ))}
      </div>
    );
  };

  return (
    <main className="min-h-screen bg-gray-50 p-6 md:p-8">
      <div className="max-w-7xl mx-auto">

        {/* Dashboard heading */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-800">
            Admin Dashboard
          </h1>

          <p className="text-gray-600 mt-2">
            Manage your events and ticket availability.
          </p>
        </div>

        {/* Success and error messages */}
        {message && (
          <p className="mb-5 rounded-lg bg-green-100 p-3 text-green-700">
            {message}
          </p>
        )}

        {error && (
          <p className="mb-5 rounded-lg bg-red-100 p-3 text-red-700">
            {error}
          </p>
        )}

        {/* Four dashboard buttons */}
        {activeSection === "dashboard" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">

            <button
              onClick={() => openSection("create")}
              className="bg-blue-600 text-white p-8 rounded-xl shadow-md hover:bg-blue-700 text-left transition"
            >
              <span className="text-3xl">＋</span>
              <h2 className="text-xl font-bold mt-3">
                Create Event
              </h2>
              <p className="text-blue-100 mt-2">
                Add a new event.
              </p>
            </button>

            <button
              onClick={() => openSection("manage")}
              className="bg-green-600 text-white p-8 rounded-xl shadow-md hover:bg-green-700 text-left transition"
            >
              <span className="text-3xl">☷</span>
              <h2 className="text-xl font-bold mt-3">
                Manage Events
              </h2>
              <p className="text-green-100 mt-2">
                View and update events.
              </p>
            </button>

            <button
              onClick={() => openSection("seats")}
              className="bg-purple-600 text-white p-8 rounded-xl shadow-md hover:bg-purple-700 text-left transition"
            >
              <span className="text-3xl">🎟</span>
              <h2 className="text-xl font-bold mt-3">
                Add Seats
              </h2>
              <p className="text-purple-100 mt-2">
                Increase ticket availability.
              </p>
            </button>

            <button
              onClick={() => openSection("delete")}
              className="bg-red-600 text-white p-8 rounded-xl shadow-md hover:bg-red-700 text-left transition"
            >
              <span className="text-3xl">🗑</span>
              <h2 className="text-xl font-bold mt-3">
                Delete Event
              </h2>
              <p className="text-red-100 mt-2">
                Remove eligible events.
              </p>
            </button>

          </div>
        )}

        {/* Back button for individual sections */}
        {activeSection !== "dashboard" && (
          <button
            onClick={goToDashboard}
            className="mb-6 bg-gray-700 text-white px-5 py-2 rounded-lg hover:bg-gray-800"
          >
            ← Back to Dashboard
          </button>
        )}

        {/* Create Event section */}
        {activeSection === "create" && (
          <section className="bg-white rounded-xl shadow-md p-6">
            <h2 className="text-2xl font-bold mb-5">
              {editingId !== null ? "Update Event" : "Create New Event"}
            </h2>

            <form onSubmit={handleSubmit}>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

                <input
                  name="event_code"
                  placeholder="Event Code"
                  value={form.event_code}
                  onChange={handleChange}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  name="name"
                  placeholder="Event Name"
                  value={form.name}
                  onChange={handleChange}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  name="venue"
                  placeholder="Venue"
                  value={form.venue}
                  onChange={handleChange}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  name="category"
                  placeholder="Category"
                  value={form.category}
                  onChange={handleChange}
                  required
                  className="border rounded-lg p-3"
                />

                <div>
                  <label className="block text-sm mb-1">
                    Event Date and Time
                  </label>

                  <input
                    type="datetime-local"
                    name="event_datetime"
                    value={form.event_datetime}
                    onChange={handleChange}
                    required
                    className="border rounded-lg p-3 w-full"
                  />
                </div>

                <input
                  type="number"
                  name="ticket_price"
                  placeholder="Ticket Price"
                  min="0"
                  step="0.01"
                  value={form.ticket_price}
                  onChange={handleChange}
                  required
                  className="border rounded-lg p-3"
                />

                <input
                  type="number"
                  name="available_seats"
                  placeholder="Available Seats"
                  min="0"
                  step="1"
                  value={form.available_seats}
                  onChange={handleChange}
                  required
                  className="border rounded-lg p-3"
                />

              </div>

              <div className="flex gap-3 mt-5">
                <button
                  type="submit"
                  disabled={saving}
                  className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 disabled:bg-gray-400"
                >
                  {saving
                    ? "Saving..."
                    : editingId !== null
                      ? "Update Event"
                      : "Create Event"}
                </button>

                {editingId !== null && (
                  <button
                    type="button"
                    onClick={() => {
                      setEditingId(null);
                      setForm(emptyForm);
                    }}
                    className="bg-gray-200 px-6 py-3 rounded-lg hover:bg-gray-300"
                  >
                    Cancel
                  </button>
                )}
              </div>
            </form>
          </section>
        )}

        {/* Manage Events section */}
        {activeSection === "manage" && (
          <section>
            <h2 className="text-2xl font-bold mb-5">
              Manage Events
            </h2>

            {renderEventCards("edit")}
          </section>
        )}

        {/* Add Seats section */}
        {activeSection === "seats" && (
          <section>
            <h2 className="text-2xl font-bold mb-5">
              Add Seats to Events
            </h2>

            {renderEventCards("seats")}
          </section>
        )}

        {/* Delete Event section */}
        {activeSection === "delete" && (
          <section>
            <h2 className="text-2xl font-bold mb-5">
              Delete Events
            </h2>

            <p className="text-gray-600 mb-5">
              Events with booking history cannot be deleted.
            </p>

            {renderEventCards("delete")}
          </section>
        )}

      </div>
    </main>
  );
}

export default AdminDashboard;
