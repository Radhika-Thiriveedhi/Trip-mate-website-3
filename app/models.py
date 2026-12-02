from datetime import datetime, date
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class User(UserMixin, db.Model):
    """Core user account supporting traveler, agent, hotel, and admin roles."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='traveler')  # traveler, agent, hotel, admin
    status = db.Column(db.String(20), nullable=False, default='active')  # active, inactive
    phone = db.Column(db.String(30), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    avatar = db.Column(db.String(255), nullable=True)
    company_name = db.Column(db.String(150), nullable=True)
    travel_preferences = db.Column(db.String(255), nullable=True)  # comma separated
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    trips = db.relationship('Trip', backref='traveler', lazy='dynamic', cascade='all, delete-orphan')
    bookings = db.relationship('Booking', backref='traveler', lazy='dynamic', cascade='all, delete-orphan')
    packages_created = db.relationship('TravelPackage', backref='agent', lazy='dynamic')
    hotels = db.relationship('Hotel', backref='partner', lazy='dynamic')
    hotel_reservations = db.relationship('HotelReservation', backref='traveler', lazy='dynamic')
    transport_bookings = db.relationship('TransportBooking', backref='traveler', lazy='dynamic')
    reviews = db.relationship('Review', backref='traveler', lazy='dynamic')
    favorites = db.relationship('Favorite', backref='traveler', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_active(self):
        return self.status == 'active'

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_agent(self):
        return self.role == 'agent'

    @property
    def is_hotel(self):
        return self.role == 'hotel'

    @property
    def is_traveler(self):
        return self.role == 'traveler'

    @property
    def initials(self):
        parts = (self.name or "U").split()
        return "".join(p[0].upper() for p in parts[:2])

    @property
    def display_org(self):
        return self.company_name or self.name

    def __repr__(self):
        return f'<User {self.name} ({self.role})>'


class Destination(db.Model):
    """Travel destination catalog entry with category and budget estimates."""
    __tablename__ = 'destinations'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    country = db.Column(db.String(80), nullable=False, default='India')
    state = db.Column(db.String(80), nullable=False)
    category = db.Column(db.String(50), nullable=False, default='Nature')  # Beach, Mountain, Heritage, Nature, City, Hill Station
    description = db.Column(db.Text, nullable=False)
    best_time_to_visit = db.Column(db.String(100), nullable=False, default='October - March')
    estimated_budget = db.Column(db.Float, nullable=False, default=15000.0)
    image = db.Column(db.String(255), nullable=True)
    is_popular = db.Column(db.Boolean, default=False)
    is_recommended = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    places = db.relationship('DestinationPlace', backref='destination', lazy='dynamic', cascade='all, delete-orphan')
    packages = db.relationship('TravelPackage', backref='destination', lazy='dynamic')
    trips = db.relationship('Trip', backref='destination_rel', lazy='dynamic')
    reviews = db.relationship('Review', backref='destination', lazy='dynamic')
    favorites = db.relationship('Favorite', backref='destination', lazy='dynamic')

    @property
    def average_rating(self):
        revs = [r.rating for r in self.reviews if r.rating]
        return round(sum(revs) / len(revs), 1) if revs else 4.8

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def full_location(self):
        return f"{self.name}, {self.state}, {self.country}"

    def __repr__(self):
        return f'<Destination {self.name}, {self.state}>'


class DestinationPlace(db.Model):
    """Sightseeing attraction linked to a parent destination."""
    __tablename__ = 'destination_places'

    id = db.Column(db.Integer, primary_key=True)
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id', ondelete='CASCADE'), nullable=False)
    place_name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    image = db.Column(db.String(255), nullable=True)
    entry_fee = db.Column(db.Float, default=0.0)
    timing = db.Column(db.String(100), default='9:00 AM - 6:00 PM')

    def __repr__(self):
        return f'<DestinationPlace {self.place_name}>'


class TravelPackage(db.Model):
    """Tour package created by a travel agent for a destination."""
    __tablename__ = 'travel_packages'

    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    duration_days = db.Column(db.Integer, nullable=False, default=5)
    duration_nights = db.Column(db.Integer, nullable=False, default=4)
    price = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=20)
    remaining_capacity = db.Column(db.Integer, nullable=False, default=20)
    accommodation_type = db.Column(db.String(100), default='4-Star Hotel')
    transportation_type = db.Column(db.String(100), default='Private AC Cab')
    meal_info = db.Column(db.String(100), default='Daily Breakfast Included')
    activities_info = db.Column(db.String(200), default='Guided Sightseeing & Transfers')
    description = db.Column(db.Text, nullable=True)
    image = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    inclusions = db.relationship('PackageInclusion', backref='package', lazy='dynamic', cascade='all, delete-orphan')
    bookings = db.relationship('Booking', backref='package', lazy='dynamic')
    reviews = db.relationship('Review', backref='package', lazy='dynamic')

    @property
    def duration_display(self):
        return f"{self.duration_days} Days / {self.duration_nights} Nights"

    @property
    def average_rating(self):
        revs = [r.rating for r in self.reviews if r.rating]
        return round(sum(revs) / len(revs), 1) if revs else 4.9

    @property
    def is_available(self):
        return self.is_active and self.remaining_capacity > 0

    @property
    def occupancy_percent(self):
        if self.capacity <= 0:
            return 0
        booked = max(self.capacity - self.remaining_capacity, 0)
        return int((booked / self.capacity) * 100)

    def __repr__(self):
        return f'<TravelPackage {self.title}>'


class PackageInclusion(db.Model):
    """Inclusion or exclusion line item on a travel package."""
    __tablename__ = 'package_inclusions'

    id = db.Column(db.Integer, primary_key=True)
    package_id = db.Column(db.Integer, db.ForeignKey('travel_packages.id', ondelete='CASCADE'), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(20), default='inclusion')  # inclusion, exclusion

    def __repr__(self):
        return f'<PackageInclusion {self.type}: {self.description}>'


class Trip(db.Model):
    """Personal trip planner owned by a traveler."""
    __tablename__ = 'trips'

    id = db.Column(db.Integer, primary_key=True)
    traveler_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), default='planned')  # planned, ongoing, completed, cancelled
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    itineraries = db.relationship('Itinerary', backref='trip', lazy='dynamic', cascade='all, delete-orphan', order_by='Itinerary.day_number, Itinerary.start_time')
    budget = db.relationship('TripBudget', backref='trip', uselist=False, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='trip', lazy='dynamic', cascade='all, delete-orphan', order_by='Expense.expense_date.desc()')

    @property
    def duration_days(self):
        if self.start_date and self.end_date:
            return (self.end_date - self.start_date).days + 1
        return 1

    @property
    def total_expense(self):
        return sum(e.amount for e in self.expenses)

    @property
    def completion_percentage(self):
        total = self.itineraries.count()
        if total == 0:
            return 0
        completed = self.itineraries.filter_by(is_completed=True).count()
        return int((completed / total) * 100)

    @property
    def is_upcoming(self):
        return self.start_date >= date.today() if self.start_date else False

    def __repr__(self):
        return f'<Trip {self.title}>'


class Itinerary(db.Model):
    """Day-wise scheduled activity inside a trip itinerary."""
    __tablename__ = 'itineraries'

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id', ondelete='CASCADE'), nullable=False)
    day_number = db.Column(db.Integer, nullable=False, default=1)
    activity = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=True)
    start_time = db.Column(db.String(20), nullable=True, default='09:00 AM')
    notes = db.Column(db.Text, nullable=True)
    is_completed = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Itinerary Day {self.day_number}: {self.activity}>'


class Booking(db.Model):
    """Confirmed or pending package booking with server-verified pricing."""
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    booking_reference = db.Column(db.String(32), unique=True, nullable=False, default=lambda: f"TRP-{uuid.uuid4().hex[:8].upper()}")
    traveler_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    package_id = db.Column(db.Integer, db.ForeignKey('travel_packages.id'), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    travel_date = db.Column(db.Date, nullable=False)
    travelers_count = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default='Pending')  # Pending, Confirmed, Rejected, Cancelled, Completed
    special_requests = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    travelers = db.relationship('BookingTraveler', backref='booking', lazy='dynamic', cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='booking', lazy='dynamic', cascade='all, delete-orphan')
    cancellation = db.relationship('Cancellation', backref='booking', uselist=False, cascade='all, delete-orphan')

    @property
    def is_cancellable(self):
        return self.status in ['Pending', 'Confirmed']

    @property
    def refundable_estimate(self):
        return round(self.total_amount * 0.90, 2)

    def __repr__(self):
        return f'<Booking {self.booking_reference} ({self.status})>'


class BookingTraveler(db.Model):
    """Individual passenger attached to a package booking."""
    __tablename__ = 'booking_travelers'

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id', ondelete='CASCADE'), nullable=False)
    traveler_name = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(20), default='Not Specified')
    contact_number = db.Column(db.String(30), nullable=True)

    def __repr__(self):
        return f'<BookingTraveler {self.traveler_name}>'


class Payment(db.Model):
    """Simulated payment record for package or hotel reservations."""
    __tablename__ = 'payments'

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=True)
    hotel_reservation_id = db.Column(db.Integer, db.ForeignKey('hotel_reservations.id'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(50), default='Card')  # Card, UPI, Net Banking, Cash
    status = db.Column(db.String(30), default='Completed')  # Completed, Pending, Refunded
    transaction_reference = db.Column(db.String(64), unique=True, default=lambda: f"TXN-{uuid.uuid4().hex[:10].upper()}")
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Payment {self.transaction_reference}: {self.amount}>'


class Hotel(db.Model):
    """Partner-managed accommodation property."""
    __tablename__ = 'hotels'

    id = db.Column(db.Integer, primary_key=True)
    partner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), default='India')
    description = db.Column(db.Text, nullable=True)
    rating = db.Column(db.Float, default=4.5)
    amenities = db.Column(db.String(255), default='WiFi, Swimming Pool, Spa, Free Breakfast, Airport Shuttle')
    image = db.Column(db.String(255), nullable=True)
    contact_phone = db.Column(db.String(30), nullable=True)
    contact_email = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='active')  # active, pending
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    rooms = db.relationship('RoomType', backref='hotel', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='hotel', lazy='dynamic')

    @property
    def min_price(self):
        rooms = self.rooms.all()
        return min((r.price_per_night for r in rooms), default=2500.0)

    @property
    def amenity_list(self):
        return [a.strip() for a in (self.amenities or "").split(",") if a.strip()]

    def __repr__(self):
        return f'<Hotel {self.name}, {self.city}>'


class RoomType(db.Model):
    """Room category and inventory count within a hotel."""
    __tablename__ = 'room_types'

    id = db.Column(db.Integer, primary_key=True)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotels.id', ondelete='CASCADE'), nullable=False)
    room_name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price_per_night = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, default=2)  # guests per room
    total_rooms = db.Column(db.Integer, default=10)
    available_rooms = db.Column(db.Integer, default=10)
    image = db.Column(db.String(255), nullable=True)
    amenities = db.Column(db.String(255), default='King Bed, City View, En-suite Bath, WiFi, Mini Bar')

    # Relationships
    reservations = db.relationship('HotelReservation', backref='room_type', lazy='dynamic')

    def __repr__(self):
        return f'<RoomType {self.room_name} ({self.hotel.name if self.hotel else ""})>'


class HotelReservation(db.Model):
    """Date-bounded hotel stay reservation."""
    __tablename__ = 'hotel_reservations'

    id = db.Column(db.Integer, primary_key=True)
    reservation_reference = db.Column(db.String(32), unique=True, default=lambda: f"HTL-{uuid.uuid4().hex[:8].upper()}")
    traveler_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    room_type_id = db.Column(db.Integer, db.ForeignKey('room_types.id'), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    rooms_count = db.Column(db.Integer, default=1)
    guests_count = db.Column(db.Integer, default=2)
    nightly_rate = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default='Confirmed')  # Pending, Confirmed, Cancelled, Completed
    special_requests = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    payments = db.relationship('Payment', backref='hotel_reservation', lazy='dynamic')
    cancellation = db.relationship('Cancellation', backref='hotel_reservation', uselist=False)

    @property
    def nights(self):
        if self.check_in and self.check_out:
            n = (self.check_out - self.check_in).days
            return max(n, 1)
        return 1

    def __repr__(self):
        return f'<HotelReservation {self.reservation_reference}>'


class TransportOption(db.Model):
    """Intercity transit listing (cab, bus, train, or flight)."""
    __tablename__ = 'transport_options'

    id = db.Column(db.Integer, primary_key=True)
    provider_name = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # Cab, Bus, Train, Flight
    source = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, default=40)
    remaining_seats = db.Column(db.Integer, default=40)
    schedule = db.Column(db.String(100), default='Daily 08:00 AM')
    duration_estimate = db.Column(db.String(50), default='4 Hours')
    vehicle_number = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)

    # Relationships
    bookings = db.relationship('TransportBooking', backref='transport', lazy='dynamic')

    @property
    def is_full(self):
        return self.remaining_seats <= 0

    def __repr__(self):
        return f'<TransportOption {self.type}: {self.source} -> {self.destination}>'


class TransportBooking(db.Model):
    """Traveler seat reservation on a transport schedule."""
    __tablename__ = 'transport_bookings'

    id = db.Column(db.Integer, primary_key=True)
    booking_reference = db.Column(db.String(32), unique=True, default=lambda: f"TRN-{uuid.uuid4().hex[:8].upper()}")
    traveler_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    transport_id = db.Column(db.Integer, db.ForeignKey('transport_options.id'), nullable=False)
    travel_date = db.Column(db.Date, nullable=False)
    passengers = db.Column(db.Integer, default=1)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default='Confirmed')  # Pending, Confirmed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<TransportBooking {self.booking_reference}>'


class TripBudget(db.Model):
    """Target budget configured for a traveler trip."""
    __tablename__ = 'trip_budgets'

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id', ondelete='CASCADE'), nullable=False, unique=True)
    estimated_budget = db.Column(db.Float, nullable=False, default=25000.0)
    currency = db.Column(db.String(10), default='INR')
    notes = db.Column(db.Text, nullable=True)

    @property
    def remaining_budget(self):
        return max(self.estimated_budget - self.trip.total_expense, 0.0)

    @property
    def budget_spent_percent(self):
        if self.estimated_budget <= 0:
            return 0
        return min(int((self.trip.total_expense / self.estimated_budget) * 100), 100)

    def __repr__(self):
        return f'<TripBudget Trip {self.trip_id}: {self.estimated_budget}>'


class Expense(db.Model):
    """Individual expense entry logged under a trip."""
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id', ondelete='CASCADE'), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Hotel, Transportation, Food, Activities, Shopping, Other
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    expense_date = db.Column(db.Date, nullable=False, default=date.today)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Expense {self.category}: {self.amount}>'


class Review(db.Model):
    """Customer rating and written review for destinations, packages, or hotels."""
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    traveler_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id'), nullable=True)
    package_id = db.Column(db.Integer, db.ForeignKey('travel_packages.id'), nullable=True)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotels.id'), nullable=True)
    rating = db.Column(db.Integer, nullable=False, default=5)  # 1 to 5
    comment = db.Column(db.Text, nullable=False)
    is_verified = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def star_range(self):
        return range(max(min(self.rating or 5, 5), 1))

    def __repr__(self):
        return f'<Review by User {self.traveler_id}: {self.rating} stars>'


class Favorite(db.Model):
    """Saved destination or package in a traveler wishlist."""
    __tablename__ = 'favorites'

    id = db.Column(db.Integer, primary_key=True)
    traveler_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('destinations.id'), nullable=True)
    package_id = db.Column(db.Integer, db.ForeignKey('travel_packages.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Favorite User {self.traveler_id}>'


class Notification(db.Model):
    """In-app notification alert for platform events."""
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    category = db.Column(db.String(50), default='info')  # success, warning, info, booking
    link = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Notification for User {self.user_id}: {self.title}>'


class Cancellation(db.Model):
    """Cancellation audit and refund record."""
    __tablename__ = 'cancellations'

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=True)
    hotel_reservation_id = db.Column(db.Integer, db.ForeignKey('hotel_reservations.id'), nullable=True)
    reason = db.Column(db.Text, nullable=False)
    refund_amount = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(30), default='Approved')  # Requested, Approved, Processed, Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Cancellation Ref: Booking {self.booking_id or self.hotel_reservation_id}>'
