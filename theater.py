# New Year's Eve Movie Marathon
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
# - Level 1 (open_seats): Loop through rows and seats (1-based) and save every "O" as (row, seat).
# - Level 2 (all_spots): Slide a window of length `size` across each row and keep spots where all 
# seats are "O".
# - Level 3 (best_spot): Check valid spots with open/wall space on both sides, measure distance 
# to theater center, and break ties by back row first then leftmost seat.
# - Level 4 (run_night): Copy the chart, handle book/cancel events in order, and scan the 
# waitlist once after seats open up.
# - Level 5 (marathon_plan): Use dynamic programming across shows to minimize moves first, then 
# total distance from the middle.
# - Commit to GitHub after finishing levels so progress is saved step by step.

from data import CHART, EVENTS, SHOWS


# -------- Level 1 --------
# Every open seat, as a list of (row, seat).
def open_seats(chart):
    seats = []
    # start=1 makes row and seat numbers match theater numbering (starting at 1)
    for row_num, row in enumerate(chart, start=1):
        for seat_num, seat in enumerate(row, start=1):
            if seat == "O":
                seats.append((row_num, seat_num))
    return seats

# -------- Level 2 --------
# Every way to seat `size` people side by side in one row.
# Each way is a list of (row, seat).
def all_spots(chart, size):
    if size <= 0:
        return []
    
    spots = []
    for row_num, row in enumerate(chart, start=1):
        # Slide a window of length `size` from left to right across the row
        for start_idx in range(len(row) - size + 1):
            window = row[start_idx : start_idx + size]
            if all(seat == "O" for seat in window):
                spot = [(row_num, start_idx + offset + 1) for offset in range(size)]
                spots.append(spot)
    return spots


# -------- Level 3 --------
# The (row, seat) of the leftmost seat of the best spot, or None.
# The README has the space rule, the distance rule and the tie rules.
def best_spot(chart, size):
    return None


# -------- Level 4 --------
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist).
def run_night(chart, events):
    return None


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    return None


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))
