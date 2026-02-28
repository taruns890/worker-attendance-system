class AttendanceTracker:
    def __init__(self):
        self.previous_state = None
        self.segment_start = None
        self.working_periods = []

    def update(self, current_state, current_time):
        if self.previous_state is None:
            self.previous_state = current_state
            if current_state:
                self.segment_start = 0.0

        elif current_state != self.previous_state:
            if current_state:
                self.segment_start = current_time
            else:
                if self.segment_start is not None:
                    self.working_periods.append(
                        (self.segment_start,
                         current_time,
                         current_time - self.segment_start)
                    )
                    self.segment_start = None

            self.previous_state = current_state

    def finalize(self, total_time):
        if self.segment_start is not None:
            self.working_periods.append(
                (self.segment_start,
                 total_time,
                 total_time - self.segment_start)
            )