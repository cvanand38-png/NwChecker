import subprocess
import sys
import time


def ping_server(server_name, duration_minutes):
    """Continuously ping the specified server for the given duration, counting pings and timeouts."""
    duration_seconds = duration_minutes * 60
    end_time = time.time() + duration_seconds

    total_pings = 0
    timeout_count = 0
    last_timeout_count = 0

    # Choose command that sends a single ping each time
    if sys.platform.startswith("win"):
        base_command = ["ping", "-n", "1", server_name]
        timeout_strings = ["Request timed out.", "General failure.", "Destination host unreachable."]
    else:
        base_command = ["ping", "-c", "1", server_name]
        timeout_strings = ["100% packet loss", "Request timeout"]

    while time.time() < end_time:
        try:
            result = subprocess.run(
                base_command,
                capture_output=True,
                text=True,
                check=False,
            )
        except Exception as e:
            print(f"Failed to run ping: {e}")
            break

        total_pings += 1

        stdout_lower = result.stdout.lower()
        # Detect timeout / failure based on known strings or non‑zero return code
        timed_out = result.returncode != 0 or any(s.lower() in stdout_lower for s in timeout_strings)
        if timed_out:
            timeout_count += 1

        # Print current ping count every ping
        print(f"Ping #{total_pings} - {'TIMEOUT' if timed_out else 'OK'}")

        # Print failure count only when it changes
        if timeout_count != last_timeout_count:
            print(f"Timeout count: {timeout_count}")
            last_timeout_count = timeout_count

        # Small delay to avoid spamming too fast (optional; adjust if you want)
        time.sleep(1)

    print(f"\nDone. Total pings: {total_pings}, total timeouts: {timeout_count}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ping_goole.py <server_name> [duration_minutes]")
        print("Example: python ping_goole.py google.com 10")
        print("Example: python ping_goole.py google.com")
        print("Note: duration_minutes is optional (defaults to 10), maximum is 1000 minutes")
        sys.exit(1)
    
    server_name = sys.argv[1]
    
    # Get duration from command line, default to 10 if not provided
    if len(sys.argv) >= 3:
        try:
            duration_minutes = int(sys.argv[2])
            if duration_minutes <= 0:
                print("Error: Duration must be greater than 0")
                sys.exit(1)
            if duration_minutes > 1000:
                print("Error: Maximum duration is 1000 minutes")
                sys.exit(1)
        except ValueError:
            print("Error: Duration must be a valid number")
            sys.exit(1)
    else:
        duration_minutes = 10
    
    print(f"Starting to ping {server_name} for {duration_minutes} minute(s)...\n")
    ping_server(server_name, duration_minutes)