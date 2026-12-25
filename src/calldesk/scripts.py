"""What to ask, what to agree and what to check, for each topic a call can help with.

These are my own drafts, not Booking.com scripts. A partner team should check them against its own rules first.
"""
SCRIPTS = {
    "checkin": ("What happens when a guest arrives after your front desk closes?", "Write the arrival steps in one message and send it two days before check-in.", "Ask someone who has never visited to follow the message."),
    "find": ("If I came by taxi tonight, what would I see from the road?", "Check the map pin, then add one landmark and a photo of the entrance.", "Open the pin on a phone and walk from it to the door."),
    "listing": ("Which photo on your listing is furthest from how the room looks today?", "Replace the oldest photos and remove any facility you no longer offer.", "Compare each listed facility with the building, one by one."),
    "charges": ("Which costs does a guest first hear about at the desk?", "List every fee and deposit, with the amount, before the guest books.", "Read the listing and add up the full price of one night."),
    "parking": ("Where does a guest with a car actually stop on a busy evening?", "State the price, the number of spaces and the nearest other car park.", "Check that the parking details match what the desk tells guests."),
    "reply": ("Who answers guest messages in the evening and on weekends?", "Name one person for each shift and prepare answers to the five common questions.", "Time the replies for one week."),
    "clean": ("Who looks at a room after it is cleaned and before it is given out?", "Add a two-minute second check: bathroom, bedding, bin and smell.", "Count rooms sent back in one week."),
    "noise": ("Which rooms get the noise, and at what time?", "Tell guests in the listing, and offer the quiet rooms first to people who ask.", "Note the room number for every noise complaint."),
    "breakfast": ("What do guests ask for at breakfast that you do not have?", "Put a sample menu and the hours in the listing, then add one item guests ask for.", "Ask ten guests on the way out."),
    "staff": ("At what hour is the desk busiest, and how many people are on it?", "Move one person to the busiest hour and agree one greeting for everybody.", "Watch one busy hour a week."),
    "wifi": ("In which rooms does the signal drop?", "Test every floor, move or restart the router, and put the password in each room.", "Keep a list of rooms with weak signal."),
}
OPENING = "Hello, this is {caller} from the partner team. I looked at your guest reviews. {complaints} of {reviews} guests mentioned {topic}. Could we spend five minutes on that one thing?"
