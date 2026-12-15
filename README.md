# Parking Lot Management System

A simple parking management application developed using Python, Tkinter and SQLite. It helps manage vehicle entry and exit, parking slot availability and parking fees.

## Features

- Park a vehicle in the first available slot
- Automatically assign a parking slot
- Remove a vehicle and calculate its parking fee
- View available and occupied slots
- Search vehicle details using Vehicle ID
- View parking history
- View total collected parking revenue
- Store data in an SQLite database

## Technologies Used

- Python 3
- Tkinter
- SQLite
- SQL

## Project Structure

```text
ParkingManagementSystem/
├── database/
│   └── (parking_system.db is created when the program runs)
├── src/
│   └── parking_management.py
├── README.md
└── .gitignore
```

## Requirements

- Python 3.8 or later
- Tkinter (included with most standard Python installations)
- SQLite (included with Python)

No external Python packages are required.

## Step 1: Download the project

Download or clone this repository and open the `ParkingManagementSystem` folder in VS Code.

## Step 2: Run the application

Open a terminal in the main project folder and run:

```bash
python src/parking_management.py
```

The application creates the database and 50 parking slots automatically on the first run.

## Step 3: Use the application

1. Enter a Vehicle ID and registration number.
2. Click **Park Vehicle** to assign an available slot.
3. Enter the same Vehicle ID and click **Remove Vehicle** when the vehicle exits.
4. The parking fee is calculated at Rs. 20 per hour, with a minimum charge of one hour.
5. Use **View Parking Slots** to see slot availability.
6. Use **Search Vehicle** to view vehicle details.
7. Use **View Parking History** to see previous entries and exits.
8. Use **Revenue Summary** to see active vehicles, available slots and total collected fees.

## Database

The application creates two tables:

### ParkingSlots

- `slot_id`: Unique parking slot ID
- `level`: Parking level
- `available`: 1 means available, 0 means occupied

### Vehicles

- `vehicle_id`: Vehicle identifier
- `reg_number`: Vehicle registration number
- `slot_id`: Assigned parking slot
- `entry_time`: Vehicle entry time
- `exit_time`: Vehicle exit time
- `fee`: Calculated parking fee

The SQLite database file is created locally inside the `database` folder.

## Limitations

- Uses a fixed set of 50 parking slots.
- Uses a simple first-available-slot allocation method.
- Parking fee is fixed at Rs. 20 per hour.
- This is a basic academic project and does not include online payments or multiple users.

## Future Improvements

- Add administrator login.
- Add different parking rates for different vehicle types.
- Add a graphical parking occupancy chart.
- Add payment status and receipt generation.

## Author

Add your name and details here.
