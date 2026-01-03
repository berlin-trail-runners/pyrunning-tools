from instagram_announcement_generator import InstagramAnnouncementGenerator, AnnouncementContent

generator = InstagramAnnouncementGenerator()

content = AnnouncementContent(
    title="Your Event Title",
    body="Event description here",
    date="November 5",
    time="7:00 PM",
    location="Meeting Point"
)

generator.generate_announcement(content, output_dir="my_announcement")