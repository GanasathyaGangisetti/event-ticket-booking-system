
import { useEffect, useMemo, useState } from "react";
import { getEvents } from "../services/api";

const API_URL = "http://127.0.0.1:8000";

function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [quantities, setQuantities] = useState({});
  const [bookingMessage, setBookingMessage] = useState("");
  const [bookingError, setBookingError] = useState("");
  const [bookingLoading, setBookingLoading] = useState(null);

  // Search and filter states
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [venue, setVenue] = useState("");
  const [date, setDate] = useState("");
  const [maxPrice, setMaxPrice] = useState("");

  // Load events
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

  // Get unique event categories
  const categories = [
    ...new Set(events.map((event) => event.category)),
  ];

  // Apply search and filters
  const filteredEvents = useMemo(() => {
    return events.filter((event) => {
      const searchText = search.toLowerCase();

      const matchesSearch =
        event.name.toLowerCase().includes(searchText) ||
        event.venue.toLowerCase().includes(searchText) ||
        event.category.toLowerCase().includes(searchText);

      const matchesCategory =
        category === "all" || event.category === category;

      const matchesVenue =
        venue === "" ||
        event.venue.toLowerCase().includes(venue.toLowerCase());

      const matchesDate =
        date === "" ||
        event.event_datetime.startsWith(date);

      const matchesPrice =
        maxPrice === "" ||
        event.ticket_price <= Number(maxPrice);

      return (
        matchesSearch &&
        matchesCategory &&
        matchesVenue &&
        matchesDate &&
        matchesPrice
      );
    });
  }, [events, search, category, venue, date, maxPrice]);

  // Book tickets
  const handleBooking = async (event) => {
    setBookingMessage("");
    setBookingError("");

    const token = localStorage.getItem("access_token");

    if (!token) {
      setBookingError("Please login before booking tickets.");
      return;
    }

    const tickets = Number(quantities[event.id] ?? 1);

    if (!Number.isInteger(tickets) || tickets < 1) {
      setBookingError("Please enter a valid whole number of tickets.");
      return;
    }

    if (tickets > event.available_seats) {
      setBookingError("Not enough seats available.");
      return;
    }

    setBookingLoading(event.id);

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

      setBookingMessage(
        `Booking successful! Booking ID: ${data.id}. Total: ₹${data.total_price}`
      );

      const updatedEvents = await getEvents();
      setEvents(updatedEvents);

      setQuantities((previous) => ({
        ...previous,
        [event.id]: 1,
      }));
    } catch (err) {
      setBookingError(err.message);
    } finally {
      setBookingLoading(null);
    }
  };

  if (loading) {
    return <p className="p-8">Loading events...</p>;
  }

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

      {/* Search and filters */}
      <div className="bg-white p-5 rounded-xl shadow-md mb-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <input
          type="text"
          placeholder="Search events..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="border rounded-lg p-3"
        />

        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="border rounded-lg p-3"
        >
          <option value="all">All Categories</option>

          {categories.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>

        <input
          type="text"
          placeholder="Filter by venue"
          value={venue}
          onChange={(e) => setVenue(e.target.value)}
          className="border rounded-lg p-3"
        />

        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          className="border rounded-lg p-3"
        />

        {/* Maximum price */}
        <input
          type="number"
          min="0"
          step="100"
          placeholder="Maximum price"
          value={maxPrice}
          onChange={(e) => setMaxPrice(e.target.value)}
          className="border rounded-lg p-3"
        />
      </div>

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

      <p className="mb-4 text-gray-600">
        Showing {filteredEvents.length} events
      </p>

      {filteredEvents.length === 0 ? (
        <p>No events match your search or filters.</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredEvents.map((event) => (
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

              {/* Ticket quantity */}
              <label className="block mt-4 text-sm font-medium">
                Number of tickets
              </label>

              <input
                type="number"
                min="1"
                max={event.available_seats}
                step="1"
                value={quantities[event.id] ?? 1}
                onChange={(e) => {
                  const value = e.target.value;

                  setQuantities((previous) => ({
                    ...previous,
                    [event.id]: value,
                  }));
                }}
                onBlur={() => {
                  const value = Number(quantities[event.id]);

                  setQuantities((previous) => ({
                    ...previous,
                    [event.id]:
                      Number.isInteger(value) &&
                      value >= 1 &&
                      value <= event.available_seats
                        ? value
                        : 1,
                  }));
                }}
                className="w-full border rounded-lg p-2 mt-1"
                disabled={event.available_seats <= 0}
              />

              <button
                onClick={() => handleBooking(event)}
                disabled={
                  event.available_seats <= 0 ||
                  bookingLoading === event.id
                }
                className="w-full mt-5 bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 disabled:bg-gray-400"
              >
                {bookingLoading === event.id
                  ? "Booking..."
                  : "Book Tickets"}
              </button>
            </div>
          ))}
        </div>
      )}
    </main>
  );
}

export default Events;
