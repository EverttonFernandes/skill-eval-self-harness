# Synthetic reservation fixture

A plain Java `ReservationService` accepts a slot count and calls a `ReservationRepository` interface on success. Counts from 1 to 4 inclusive are valid. Success records the requested count and returns a reservation with that count. Invalid counts throw `IllegalArgumentException` and leave recorded reservations unchanged. The repository interface can be mocked or backed by an in-memory fake. There are no Spring, HTTP, or database dependencies in this fixture.
