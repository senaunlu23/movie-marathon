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


def _has_side_space(row, start_seat, size):
    """Return True if there is an open seat ('O') or row wall on both sides."""
    left_idx = start_seat - 2          # seat just left of start_seat (0-based)
    right_idx = start_seat - 1 + size  # seat just right of the group (0-based)

    left_clear = left_idx < 0 or row[left_idx] == "O"
    right_clear = right_idx >= len(row) or row[right_idx] == "O"
    return left_clear and right_clear

def _spot_distance(chart, row_num, start_seat, size):
    """Compute distance from the theater's center row and middle seat."""
    num_rows = len(chart)
    num_cols = len(chart[0]) if num_rows > 0 else 0

    mid_row = (num_rows + 1) / 2
    mid_col = (num_cols + 1) / 2

    end_seat = start_seat + size - 1
    group_mid = (start_seat + end_seat) / 2

    return abs(row_num - mid_row) + abs(group_mid - mid_col)

# -------- Level 3 --------
# The (row, seat) of the leftmost seat of the best spot, or None.
# The README has the space rule, the distance rule and the tie rules.
def best_spot(chart, size):
    best = None
    best_key = None

    for spot in all_spots(chart, size):
        row_num, start_seat = spot[0]
        row = chart[row_num - 1]

        if not _has_side_space(row, start_seat, size):
            continue

        dist = _spot_distance(chart, row_num, start_seat, size)
        # Smaller tuple wins: smallest distance, largest row_num (-row_num), smallest start_seat
        key = (dist, -row_num, start_seat)

        if best_key is None or key < best_key:
            best_key = key
            best = (row_num, start_seat)

    return best


def _set_seats(grid, row_num, start_seat, size, mark):
    """Set `size` seats in `grid` (list of character lists) to `mark` ('X' or 'O')."""
    for offset in range(size):
        grid[row_num - 1][start_seat - 1 + offset] = mark

def _grid_to_chart(grid):
    """Turn a list of character lists back into a list of row strings."""
    return ["".join(row) for row in grid]

# -------- Level 4 --------
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist).
def run_night(chart, events):
    grid = [list(row) for row in chart]  # Copy so original chart isn't modified
    seated = {}       # name -> (row, seat)
    group_sizes = {}  # name -> size (used when freeing seats or checking waitlist)
    waitlist = []     # list of names

    for event in events:
        action = event[0]

        if action == "book":
            _, name, size = event
            group_sizes[name] = size
            spot = best_spot(_grid_to_chart(grid), size)
            if spot is not None:
                _set_seats(grid, spot[0], spot[1], size, "X")
                seated[name] = spot
            else:
                waitlist.append(name)

        elif action == "cancel":
            _, name = event
            if name in seated:
                row_num, start_seat = seated.pop(name)
                size = group_sizes[name]
                _set_seats(grid, row_num, start_seat, size, "O")

                # Scan waitlist once in order; seat who fits now, skip who doesn't
                still_waiting = []
                for w_name in waitlist:
                    w_size = group_sizes[w_name]
                    spot = best_spot(_grid_to_chart(grid), w_size)
                    if spot is not None:
                        _set_seats(grid, spot[0], spot[1], w_size, "X")
                        seated[w_name] = spot
                    else:
                        still_waiting.append(w_name)
                waitlist = still_waiting

            elif name in waitlist:
                waitlist.remove(name)

    return (_grid_to_chart(grid), seated, waitlist)


def _valid_start_spots(chart, size):
    """Return all (row, seat) starting spots that fit `size` and have side space."""
    valid = []
    for spot in all_spots(chart, size):
        row_num, start_seat = spot[0]
        row = chart[row_num - 1]
        if _has_side_space(row, start_seat, size):
            valid.append((row_num, start_seat))
    return valid


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    if not shows:
        return []

    charts = [chart for _, chart in shows]
    options_by_show = [_valid_start_spots(chart, size) for chart in charts]

    # If any show has zero valid spots, no complete plan is possible
    if any(len(opts) == 0 for opts in options_by_show):
        return None

    # Track best state per spot at each show: (moves_so_far, distance_so_far, previous_spot)
    history = []
    first_show = {}
    for spot in options_by_show[0]:
        dist = _spot_distance(charts[0], spot[0], spot[1], size)
        first_show[spot] = (0, dist, None)
    history.append(first_show)

    for show_idx in range(1, len(charts)):
        curr_show = {}
        for curr_spot in options_by_show[show_idx]:
            curr_dist = _spot_distance(charts[show_idx], curr_spot[0], curr_spot[1], size)
            best_entry = None

            for prev_spot, (prev_moves, prev_dist, _) in history[show_idx - 1].items():
                # 0 if staying in the same spot, 1 if moving to a different spot
                move_cost = 0 if prev_spot == curr_spot else 1
                candidate = (prev_moves + move_cost, prev_dist + curr_dist, prev_spot)

                # Compare (moves, distance) first; smaller tuple wins
                if best_entry is None or candidate[:2] < best_entry[:2]:
                    best_entry = candidate

            curr_show[curr_spot] = best_entry
        history.append(curr_show)

    # Choose the best ending spot after the final show
    end_spot = min(history[-1].keys(), key=lambda s: history[-1][s][:2])

    # Trace backwards from the last show to the first show, then reverse
    plan = []
    curr = end_spot
    for show_idx in range(len(history) - 1, -1, -1):
        plan.append(curr)
        curr = history[show_idx][curr][2]
    plan.reverse()
    return plan


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))