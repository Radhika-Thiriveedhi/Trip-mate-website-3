import os
import sys
from datetime import date, datetime, timedelta

# Ensure parent directory is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db
from app.models import (
    User, Destination, DestinationPlace, TravelPackage, PackageInclusion,
    Trip, Itinerary, TripBudget, Expense, Booking, BookingTraveler,
    Payment, Hotel, RoomType, HotelReservation, TransportOption,
    TransportBooking, Review, Notification
)


def seed_database():
    app = create_app('development')
    with app.app_context():
        print("Initializing TripMate database tables...")
        # Create instance dir if not exists
        os.makedirs(os.path.join(app.root_path, '..', 'instance'), exist_ok=True)
        db.drop_all()
        db.create_all()

        print("Seeding Users for all 4 roles...")
        # 1. Administrator
        admin = User(
            name="Platform Administrator",
            email="admin@tripmate.com",
            role="admin",
            status="active",
            phone="+91 98765 00001",
            bio="Lead Administrator overseeing TripMate operations, partner verification, and analytics."
        )
        admin.set_password("admin123")
        db.session.add(admin)

        # 2. Travel Agent
        agent = User(
            name="Rajesh Verma",
            email="agent@tripmate.com",
            role="agent",
            status="active",
            phone="+91 98765 00002",
            company_name="Royal Horizon Journeys",
            bio="Licensed tour operator specializing in experiential Indian packages, hill stations, and coastal retreats."
        )
        agent.set_password("agent123")
        db.session.add(agent)

        # 3. Hotel Partner
        hotelier = User(
            name="Meera Sen",
            email="hotel@tripmate.com",
            role="hotel",
            status="active",
            phone="+91 98765 00003",
            company_name="Serene Heritage Hospitality",
            bio="Managing boutique resorts and luxury heritage estates across premier leisure destinations."
        )
        hotelier.set_password("hotel123")
        db.session.add(hotelier)

        # 4. Traveler / Customer
        traveler = User(
            name="Aarav Sharma",
            email="traveler@tripmate.com",
            role="traveler",
            status="active",
            phone="+91 98765 00004",
            bio="Avid weekend trekker and cultural explorer seeking authentic local cuisines and hidden gems.",
            travel_preferences="Beach, Nature, Mountain, Photography"
        )
        traveler.set_password("traveler123")
        db.session.add(traveler)

        db.session.commit()

        print("Seeding Top Indian Destinations & Attractions...")
        dest_goa = Destination(
            name="Goa",
            country="India",
            state="Goa",
            category="Beach",
            best_time_to_visit="November - February",
            estimated_budget=16000.0,
            image="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=1000&auto=format&fit=crop&q=80",
            description="Sun-kissed golden beaches, Portuguese colonial architecture, vibrant shacks, water sports, and tranquil backwaters along the Mandovi River.",
            is_popular=True,
            is_recommended=True
        )
        dest_manali = Destination(
            name="Manali",
            country="India",
            state="Himachal Pradesh",
            category="Mountain",
            best_time_to_visit="October - June",
            estimated_budget=18500.0,
            image="https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=1000&auto=format&fit=crop&q=80",
            description="Majestic snow-capped Himalayan peaks, Rohtang Pass, apple orchards, Solang valley adventure sports, and scenic wooden chalets.",
            is_popular=True,
            is_recommended=True
        )
        dest_kerala = Destination(
            name="Kerala",
            country="India",
            state="Kerala",
            category="Nature",
            best_time_to_visit="September - March",
            estimated_budget=20000.0,
            image="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=1000&auto=format&fit=crop&q=80",
            description="God's Own Country featuring emerald backwaters in Alleppey, rolling tea hills in Munnar, Ayurvedic sanctuaries, and serene coastal cliffs.",
            is_popular=True,
            is_recommended=True
        )
        dest_jaipur = Destination(
            name="Jaipur",
            country="India",
            state="Rajasthan",
            category="Heritage",
            best_time_to_visit="October - March",
            estimated_budget=15000.0,
            image="https://images.unsplash.com/photo-1599661046289-e31897846e41?w=1000&auto=format&fit=crop&q=80",
            description="The Pink City of Maharajas, grand palaces, Amber Fort, bustling bazaars of handcrafted textiles, and royal Rajputana gastronomy.",
            is_popular=True,
            is_recommended=False
        )
        dest_ooty = Destination(
            name="Ooty",
            country="India",
            state="Tamil Nadu",
            category="Hill Station",
            best_time_to_visit="March - June",
            estimated_budget=14000.0,
            image="https://images.unsplash.com/photo-1589182373726-e4f658ab50f0?w=1000&auto=format&fit=crop&q=80",
            description="Queen of the Nilgiris known for aromatic tea gardens, the UNESCO Nilgiri Mountain Toy Train, tranquil lakes, and misty pine valleys.",
            is_popular=True,
            is_recommended=False
        )

        dest_hyderabad = Destination(
            name="Hyderabad",
            country="India",
            state="Telangana",
            category="City",
            best_time_to_visit="October - February",
            estimated_budget=14000.0,
            image="https://images.unsplash.com/photo-1572445271230-a78b5944a659?w=1000&auto=format&fit=crop&q=80",
            description="City of Pearls blending iconic Qutb Shahi heritage, Charminar markets, Golconda Fort, and modern tech hubs.",
            is_popular=True,
            is_recommended=True
        )
        db.session.add_all([dest_goa, dest_manali, dest_kerala, dest_jaipur, dest_ooty, dest_hyderabad])
        db.session.commit()

        # Destination places / attractions
        places = [
            DestinationPlace(destination_id=dest_goa.id, place_name="Calangute & Baga Beaches", description="Famous beach strip with water sports and beach shacks.", timing="6:00 AM - 10:00 PM", entry_fee=0.0),
            DestinationPlace(destination_id=dest_goa.id, place_name="Fort Aguada", description="17th-century Portuguese fortress overlooking the Arabian Sea.", timing="9:00 AM - 5:30 PM", entry_fee=50.0),
            DestinationPlace(destination_id=dest_manali.id, place_name="Solang Valley", description="Hub for paragliding, zorbing, and winter snow skiing.", timing="8:00 AM - 6:00 PM", entry_fee=0.0),
            DestinationPlace(destination_id=dest_manali.id, place_name="Rohtang Pass", description="High mountain pass offering panoramic snow views.", timing="6:00 AM - 4:00 PM", entry_fee=500.0),
            DestinationPlace(destination_id=dest_kerala.id, place_name="Alleppey Backwaters", description="Cruise through canals, coconut groves, and paddy fields on a traditional houseboat.", timing="All Day", entry_fee=0.0),
            DestinationPlace(destination_id=dest_kerala.id, place_name="Munnar Tea Estates", description="Lush rolling hills covered with century-old tea plantations.", timing="9:00 AM - 5:00 PM", entry_fee=100.0),
            DestinationPlace(destination_id=dest_jaipur.id, place_name="Amber Palace & Fort", description="Majestic hill fortress with ornate courtyards and Sheesh Mahal mirror work.", timing="8:00 AM - 5:30 PM", entry_fee=200.0),
            DestinationPlace(destination_id=dest_ooty.id, place_name="Nilgiri Mountain Railway", description="UNESCO heritage toy train winding through misty Nilgiri hills.", timing="Scheduled", entry_fee=250.0),
            DestinationPlace(destination_id=dest_hyderabad.id, place_name="Charminar", description="Iconic 1591 arch monument in the heart of Old Hyderabad.", timing="9:30 AM - 5:30 PM", entry_fee=25.0),
            DestinationPlace(destination_id=dest_hyderabad.id, place_name="Golconda Fort", description="Ancient diamond capital citadel with panoramic city views.", timing="9:00 AM - 5:30 PM", entry_fee=25.0),
        ]
        db.session.add_all(places)
        db.session.commit()

        print("Seeding Travel Packages & Inclusions...")
        # Package 1: Kerala 5-Day Holiday Package (matches prompt example)
        pkg_kerala = TravelPackage(
            agent_id=agent.id,
            destination_id=dest_kerala.id,
            title="Kerala 5-Day Backwater & Hill Holiday",
            duration_days=5,
            duration_nights=4,
            price=18000.0,
            capacity=20,
            remaining_capacity=18,
            accommodation_type="4-Star Luxury Resort & Houseboat",
            transportation_type="Private AC Cab with Chauffeur",
            meal_info="Daily Breakfast & Houseboat All Meals",
            activities_info="Guided Sightseeing, Tea Tasting, Boating",
            image="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=800&auto=format&fit=crop&q=80",
            description="Experience God's Own Country with serene Munnar tea estates, Eravikulam sanctuary, and an authentic Alleppey overnight houseboat cruise."
        )

        # Package 2: Goa 4-Day Coastal Escape
        pkg_goa = TravelPackage(
            agent_id=agent.id,
            destination_id=dest_goa.id,
            title="Goa 4-Day Coastal Escape & Sunset Cruise",
            duration_days=4,
            duration_nights=3,
            price=14500.0,
            capacity=25,
            remaining_capacity=22,
            accommodation_type="4-Star Beachfront Resort",
            transportation_type="Private AC Sedan",
            meal_info="Daily Buffet Breakfast Included",
            activities_info="Mandovi River Cruise, Fort Aguada, Watersports",
            image="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=800&auto=format&fit=crop&q=80",
            description="Unwind across North & South Goa with private airport pickup, fort tours, pristine beaches, and sunset cruises."
        )

        # Package 3: Manali 5-Day Himalayan Solang Tour
        pkg_manali = TravelPackage(
            agent_id=agent.id,
            destination_id=dest_manali.id,
            title="Manali 5-Day Snow Peaks & Adventure",
            duration_days=5,
            duration_nights=4,
            price=16500.0,
            capacity=20,
            remaining_capacity=16,
            accommodation_type="Luxury Mountain Chalet with Valley View",
            transportation_type="Private SUV",
            meal_info="Breakfast & Dinner Included",
            activities_info="Solang Valley Excursion, Old Manali Walk, Hot Springs",
            image="https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=800&auto=format&fit=crop&q=80",
            description="Immerse in Himalayan serenity with guided mountain trails, bonfire nights, and adrenaline-filled snow activities."
        )

        # Package 4: Royal Jaipur 4-Day Heritage Journey
        pkg_jaipur = TravelPackage(
            agent_id=agent.id,
            destination_id=dest_jaipur.id,
            title="Royal Jaipur 4-Day Palaces & Forts Tour",
            duration_days=4,
            duration_nights=3,
            price=13500.0,
            capacity=18,
            remaining_capacity=15,
            accommodation_type="Heritage Haveli Boutique Hotel",
            transportation_type="Private AC Sedan",
            meal_info="Royal Rajasthani Breakfast Included",
            activities_info="Amber Fort Elephant/Jeep, Hawa Mahal, Chokhi Dhani",
            image="https://images.unsplash.com/photo-1599661046289-e31897846e41?w=800&auto=format&fit=crop&q=80",
            description="Walk in the footsteps of royalty with expert palace guides, gemstone artisans, and vibrant bazaars."
        )

        pkg_ooty = TravelPackage(
            agent_id=agent.id,
            destination_id=dest_ooty.id,
            title="Ooty 3-Day Nilgiri Tea & Toy Train Retreat",
            duration_days=3,
            duration_nights=2,
            price=11500.0,
            capacity=16,
            remaining_capacity=14,
            accommodation_type="Colonial Hilltop Estate Stay",
            transportation_type="Private Cab & Nilgiri Toy Train",
            meal_info="Breakfast & Evening High Tea",
            activities_info="Ooty Lake Boating, Botanical Gardens, Tea Factory",
            image="https://images.unsplash.com/photo-1589182373726-e4f658ab50f0?w=800&auto=format&fit=crop&q=80",
            description="Unwind amid misty Nilgiri pine valleys with heritage toy train rides and aromatic tea tasting."
        )
        db.session.add_all([pkg_kerala, pkg_goa, pkg_manali, pkg_jaipur, pkg_ooty])
        db.session.commit()

        # Inclusions for Kerala Package
        inclusions = [
            PackageInclusion(package_id=pkg_kerala.id, description="4 Nights accommodation (3N Resort + 1N Houseboat)", type="inclusion"),
            PackageInclusion(package_id=pkg_kerala.id, description="Private AC sedan with experienced local chauffeur", type="inclusion"),
            PackageInclusion(package_id=pkg_kerala.id, description="Daily buffet breakfast + Lunch & Dinner on houseboat", type="inclusion"),
            PackageInclusion(package_id=pkg_kerala.id, description="Sightseeing entry permits and toll taxes", type="inclusion"),
            PackageInclusion(package_id=pkg_kerala.id, description="Airfare or train tickets to Cochin", type="exclusion"),
            PackageInclusion(package_id=pkg_kerala.id, description="Personal laundry, phone calls, and tips", type="exclusion"),
            # Goa inclusions
            PackageInclusion(package_id=pkg_goa.id, description="3 Nights accommodation at beachfront resort", type="inclusion"),
            PackageInclusion(package_id=pkg_goa.id, description="Airport pickup and drop via private cab", type="inclusion"),
            PackageInclusion(package_id=pkg_goa.id, description="Sunset river cruise tickets on Mandovi river", type="inclusion"),
            PackageInclusion(package_id=pkg_goa.id, description="Motorized watersports fees", type="exclusion"),
            PackageInclusion(package_id=pkg_ooty.id, description="2 Nights hillside estate stay with breakfast", type="inclusion"),
            PackageInclusion(package_id=pkg_ooty.id, description="First-class Nilgiri Mountain Railway ride", type="inclusion"),
        ]
        db.session.add_all(inclusions)
        db.session.commit()

        print("Seeding Hotels & Rooms...")
        hotel_goa = Hotel(
            partner_id=hotelier.id,
            name="Whispering Palms Beach Resort",
            address="Candolim Beach Road, North Goa",
            city="Goa",
            state="Goa",
            rating=4.7,
            amenities="Outdoor Pool, Free High-Speed WiFi, Spa, Multi-Cuisine Dining, Beach Access",
            image="https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&auto=format&fit=crop&q=80",
            description="A tranquil beachside sanctuary surrounded by lush tropical landscaping and boutique luxury.",
            status="active"
        )
        hotel_kerala = Hotel(
            partner_id=hotelier.id,
            name="Kumarakom Lake Heritage Resort",
            address="Vembanad Lake Shore, Kumarakom",
            city="Kottayam",
            state="Kerala",
            rating=4.9,
            amenities="Infinity Pool, Traditional Ayurveda Spa, Backwater Cruise, Lake View Rooms",
            image="https://images.unsplash.com/photo-1540555700478-4be289fbecef?w=800&auto=format&fit=crop&q=80",
            description="Award-winning heritage retreat offering authentic Kerala cottages alongside serene backwaters.",
            status="active"
        )
        hotel_jaipur = Hotel(
            partner_id=hotelier.id,
            name="Royal Amber Courtyard Haveli",
            address="Civil Lines Heritage Enclave, Jaipur",
            city="Jaipur",
            state="Rajasthan",
            rating=4.8,
            amenities="Rooftop Dining, Cultural Folk Evenings, Heritage Courtyard, WiFi",
            image="https://images.unsplash.com/photo-1582719508461-905c673771fd?w=800&auto=format&fit=crop&q=80",
            description="Restored 19th-century Rajputana haveli offering hand-painted suites and courtyard dining.",
            status="active"
        )
        db.session.add_all([hotel_goa, hotel_kerala, hotel_jaipur])
        db.session.commit()

        room_goa_deluxe = RoomType(
            hotel_id=hotel_goa.id,
            room_name="Deluxe Pool-View Balcony Room",
            price_per_night=3800.0,
            capacity=2,
            total_rooms=15,
            available_rooms=13,
            amenities="King Bed, Private Balcony, AC, Mini Bar, Rain Shower",
            image="https://images.unsplash.com/photo-1590490360182-c33d57733427?w=600&auto=format&fit=crop&q=80"
        )
        room_kerala_villa = RoomType(
            hotel_id=hotel_kerala.id,
            room_name="Heritage Lake Villa with Private Courtyard",
            price_per_night=6200.0,
            capacity=3,
            total_rooms=10,
            available_rooms=8,
            amenities="Lake View, Traditional Open-to-Sky Bath, King Bed, Butler Service",
            image="https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=600&auto=format&fit=crop&q=80"
        )
        room_jaipur_suite = RoomType(
            hotel_id=hotel_jaipur.id,
            room_name="Maharaja Courtyard Suite",
            price_per_night=4900.0,
            capacity=2,
            total_rooms=8,
            available_rooms=8,
            amenities="Four-Poster Bed, Courtyard Balcony, Breakfast Included, WiFi",
            image="https://images.unsplash.com/photo-1618773928121-c32242e63f39?w=600&auto=format&fit=crop&q=80"
        )
        db.session.add_all([room_goa_deluxe, room_kerala_villa, room_jaipur_suite])
        db.session.commit()

        print("Seeding Intercity Transportation Options...")
        trans_1 = TransportOption(
            provider_name="Goa Coastal Express Cabs",
            type="Cab",
            source="Goa Airport (GOI)",
            destination="Calangute / Candolim",
            price=1200.0,
            capacity=4,
            remaining_seats=4,
            schedule="On-Demand 24x7",
            duration_estimate="45 Mins",
            vehicle_number="GA-03-A-4122"
        )
        trans_2 = TransportOption(
            provider_name="Himalayan Volvo Deluxe",
            type="Bus",
            source="New Delhi (ISBT Kashmere Gate)",
            destination="Manali Mall Road",
            price=1800.0,
            capacity=40,
            remaining_seats=28,
            schedule="Daily 06:30 PM",
            duration_estimate="12 Hours",
            vehicle_number="HP-01-B-8899"
        )
        trans_3 = TransportOption(
            provider_name="Kerala Scenic Railways",
            type="Train",
            source="Ernakulam Junction",
            destination="Alleppey",
            price=280.0,
            capacity=120,
            remaining_seats=95,
            schedule="Daily 09:15 AM",
            duration_estimate="1.5 Hours",
            vehicle_number="16301 Venad Express"
        )
        trans_4 = TransportOption(
            provider_name="Deccan Sky Airways",
            type="Flight",
            source="Hyderabad (HYD)",
            destination="Goa (GOI)",
            price=4200.0,
            capacity=160,
            remaining_seats=110,
            schedule="Daily 11:20 AM",
            duration_estimate="1 Hr 15 Mins",
            vehicle_number="DS-402"
        )
        db.session.add_all([trans_1, trans_2, trans_3, trans_4])
        db.session.commit()

        print("Seeding Sample Traveler Trip & Day-wise Itinerary (Goa 3-Day Trip matching prompt)...")
        # Matches exact prompt example:
        # 3-Day Goa Trip
        # Day 1: 10:00 AM Hotel check-in, 12:00 PM Calangute Beach, 4:00 PM Baga Beach
        # Day 2: 9:00 AM Fort Aguada, 1:00 PM Lunch, 4:00 PM Anjuna Beach
        # Day 3: 9:00 AM Breakfast, 11:00 AM Check-out, 1:00 PM Return journey
        trip_start = date.today() + timedelta(days=14)
        trip_end = trip_start + timedelta(days=2)

        sample_trip = Trip(
            traveler_id=traveler.id,
            destination_id=dest_goa.id,
            title="3-Day Goa Trip",
            start_date=trip_start,
            end_date=trip_end,
            status="planned",
            notes="Relaxing beach break with authentic Goan fish curry and Portuguese heritage."
        )
        db.session.add(sample_trip)
        db.session.flush()

        itineraries = [
            # Day 1
            Itinerary(trip_id=sample_trip.id, day_number=1, start_time="10:00 AM", activity="Hotel check-in & welcome drink", location="Candolim Beach Resort", is_completed=True),
            Itinerary(trip_id=sample_trip.id, day_number=1, start_time="12:00 PM", activity="Calangute Beach exploration & lunch", location="Calangute Beach", is_completed=True),
            Itinerary(trip_id=sample_trip.id, day_number=1, start_time="04:00 PM", activity="Baga Beach sunset and water sports", location="Baga Beach", is_completed=False),
            # Day 2
            Itinerary(trip_id=sample_trip.id, day_number=2, start_time="09:00 AM", activity="Fort Aguada lighthouse & sea view", location="Sinquerim", is_completed=False),
            Itinerary(trip_id=sample_trip.id, day_number=2, start_time="01:00 PM", activity="Goan Thali Lunch at local shack", location="Anjuna Road", is_completed=False),
            Itinerary(trip_id=sample_trip.id, day_number=2, start_time="04:00 PM", activity="Anjuna Beach flea market & sunset", location="Anjuna Beach", is_completed=False),
            # Day 3
            Itinerary(trip_id=sample_trip.id, day_number=3, start_time="09:00 AM", activity="Continental & Goan Breakfast", location="Resort Dining", is_completed=False),
            Itinerary(trip_id=sample_trip.id, day_number=3, start_time="11:00 AM", activity="Hotel check-out and souvenir shopping", location="Candolim Market", is_completed=False),
            Itinerary(trip_id=sample_trip.id, day_number=3, start_time="01:00 PM", activity="Return journey transfer to airport", location="Goa International Airport", is_completed=False),
        ]
        db.session.add_all(itineraries)

        # Budget & Expenses matching exact prompt:
        # Hotel ₹6,000 | Transportation ₹3,000 | Food ₹2,000 | Activities ₹2,000 | Other ₹1,000 = Total ₹14,000
        trip_budget = TripBudget(
            trip_id=sample_trip.id,
            estimated_budget=25000.0,
            currency="INR",
            notes="Planned budget for 3 days in North Goa"
        )
        db.session.add(trip_budget)
        db.session.flush()

        expenses = [
            Expense(trip_id=sample_trip.id, category="Hotel", amount=6000.0, description="Resort Booking Deposit", expense_date=trip_start),
            Expense(trip_id=sample_trip.id, category="Transportation", amount=3000.0, description="Airport Cab & Scooter Rental", expense_date=trip_start),
            Expense(trip_id=sample_trip.id, category="Food", amount=2000.0, description="Fisherman's Wharf Seafood Dinner", expense_date=trip_start + timedelta(days=1)),
            Expense(trip_id=sample_trip.id, category="Activities", amount=2000.0, description="Parasailing & Mandovi Sunset Cruise", expense_date=trip_start + timedelta(days=1)),
            Expense(trip_id=sample_trip.id, category="Other", amount=1000.0, description="Flea Market Souvenirs & Spices", expense_date=trip_start + timedelta(days=2)),
        ]
        db.session.add_all(expenses)
        db.session.commit()

        print("Seeding Sample Bookings & Payments...")
        booking_1 = Booking(
            booking_reference="TRP-KERALA01",
            traveler_id=traveler.id,
            package_id=pkg_kerala.id,
            travel_date=date.today() + timedelta(days=30),
            travelers_count=2,
            unit_price=18000.0,
            total_amount=36000.0,
            status="Confirmed",
            special_requests="Vegetarian breakfast preferred."
        )
        db.session.add(booking_1)
        db.session.flush()

        # Travelers
        t1 = BookingTraveler(booking_id=booking_1.id, traveler_name="Aarav Sharma", age=28, gender="Male", contact_number="+91 98765 00004")
        t2 = BookingTraveler(booking_id=booking_1.id, traveler_name="Pooja Sharma", age=26, gender="Female", contact_number="+91 98765 00005")
        p1 = Payment(booking_id=booking_1.id, amount=36000.0, method="Card", status="Completed", transaction_reference="TXN-PAY8899001")
        db.session.add_all([t1, t2, p1])

        # Hotel reservation
        hotel_res = HotelReservation(
            reservation_reference="HTL-GOA7712",
            traveler_id=traveler.id,
            room_type_id=room_goa_deluxe.id,
            check_in=date.today() + timedelta(days=45),
            check_out=date.today() + timedelta(days=47),
            rooms_count=1,
            guests_count=2,
            nightly_rate=3800.0,
            total_amount=7600.0,
            status="Confirmed"
        )
        db.session.add(hotel_res)

        # Reviews
        rev1 = Review(
            traveler_id=traveler.id,
            destination_id=dest_kerala.id,
            package_id=pkg_kerala.id,
            rating=5,
            comment="The Alleppey houseboat experience was magnificent! Flawless coordination by Royal Horizon Journeys.",
            is_verified=True
        )
        rev2 = Review(
            traveler_id=traveler.id,
            destination_id=dest_goa.id,
            hotel_id=hotel_goa.id,
            rating=5,
            comment="Whispering Palms is peaceful, beautiful, and right next to Candolim beach. Highly recommend!",
            is_verified=True
        )
        db.session.add_all([rev1, rev2])

        # Notifications
        notif1 = Notification(
            user_id=traveler.id,
            title="Booking Confirmed!",
            message="Your Kerala 5-Day Holiday Package (TRP-KERALA01) has been confirmed.",
            category="success",
            link="/bookings/" + str(booking_1.id)
        )
        db.session.add(notif1)

        db.session.commit()
        print("Database successfully seeded with realistic TripMate platform records (6 destinations, 5 packages, 3 hotels, 4 transit options)!")


if __name__ == '__main__':
    seed_database()
