
import { useEffect, useState } from "react";
import { getEvents } from "../services/api";

const API_URL = "http://127.0.0.1:8000";

function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [quantities, setQuantities] = useState({});
  const [bookingMessage, setBookingMessage] = useState("");
  const [bookingError, setBookingError] = useState("");
  const [bookingId, setBookingId] = useState(null);

  useEffect(() => {
    async function loadEvents() {
      try {
        const data = await getEvents();
        setEvents(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    loadEvents();
  }, []);

  const handleBooking = async (event) => {
    setBookingMessage("");
    setBookingError("");

    const token = localStorage.getItem("access_token");

    if (!token) {
      setBookingError("Please login before booking tickets.");
      return;
    }

    const tickets = Number(quantities[event.id] || 1);

    if (!Number.isInteger(tickets) || tickets < 1) {
      setBookingError("Please enter a valid ticket quantity.");
      return;
    }

    if (tickets > event.available_seats) {
      setBookingError("Not enough seats available.");
      return;
    }

    try {
      const response = await fetch(
        `${API_URL}/api/events/${event.id}/book`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({ tickets }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        if (response.status === 401) {
          localStorage.removeItem("access_token");
        }
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail || "Booking failed")
        );
      }

      setBookingId(data.id);
      setBookingMessage(
        `Booking successful! Booking ID: ${data.id}. Total: ₹${data.total_price}`
      );

      // Refresh event data to show updated seat availability.
      const updatedEvents = await getEvents();
      setEvents(updatedEvents);

      setQuantities((previous) => ({
        ...previous,
        [event.id]: 1,
      }));
    } catch (err) {
      setBookingError(err.message);
    }
  };

  if (loading) return <p className="p-8">Loading events...</p>;

  if (error) {
    return <p className="p-8 text-red-600">{error}</p>;
  }

  return (
    <main className="max-w-6xl mx-auto p-8">
      <h2 className="text-3xl font-bold mb-2">
        Discover Events
      </h2>

      <p className="text-gray-500 mb-8">
        Find and book tickets for upcoming events.
      </p>

      {bookingMessage && (
        <p className="mb-5 p-3 bg-green-100 text-green-700 rounded-lg">
          {bookingMessage}
        </p>
      )}

      {bookingError && (
        <p className="mb-5 p-3 bg-red-100 text-red-700 rounded-lg">
          {bookingError}
        </p>
      )}

      {events.length === 0 ? (
        <p>No upcoming events available.</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {events.map((event) => (
            <div
              key={event.id}
              className="bg-white rounded-xl shadow-md p-6 border"
            >
              <span className="text-sm text-indigo-600 font-semibold">
                {event.category}
              </span>

              <h3 className="text-xl font-bold mt-2">
                {event.name}
              </h3>

              <p className="text-gray-500 mt-2">
                {event.venue}
              </p>

              <p className="mt-3">
                {new Date(event.event_datetime).toLocaleString()}
              </p>

              <div className="flex justify-between mt-5">
                <span className="font-bold text-lg">
                  ₹{event.ticket_price}
                </span>

                <span className="text-green-600">
                  {event.available_seats} seats
                </span>
              </div>

              <label className="block mt-4 text-sm font-medium">
                Number of tickets
              </label>

              <input
                type="number"
                min="1"
                max={event.available_seats}
                value={quantities[event.id] || 1}
                onChange={(e) =>
                  setQuantities((previous) => ({
                    ...previous,
                    [event.id]: e.target.value,
                  }))
                }
                className="w-full border rounded-lg p-2 mt-1"
                disabled={event.available_seats <= 0}
              />

              <button
                onClick={() => handleBooking(event)}
                disabled={event.available_seats <= 0}
                className="w-full mt-5 bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 disabled:bg-gray-400"
              >
                Book Tickets
              </button>
            </div>
          ))}
        </div>
      )}
    </main>
  );
}

export default Events;
