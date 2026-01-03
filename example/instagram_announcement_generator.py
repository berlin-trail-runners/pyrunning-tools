import os
from PIL import Image, ImageDraw, ImageFont
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class AnnouncementContent:
    title: str
    body: str
    date: Optional[str] = None
    time: Optional[str] = None
    location: Optional[str] = None


class InstagramAnnouncementGenerator:
    def __init__(self, logo_path: Optional[str] = None):
        self.image_size = 1080
        self.margin = 100
        self.logo_size = 180
        self.logo_margin = 60
        self.logo_path = logo_path

        self.bg_color = (255, 255, 255)
        self.text_color = (0, 0, 0)

        self.max_chars_per_slide = 400

    def _get_font(self, size: int) -> ImageFont.FreeTypeFont:
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
        except:
            try:
                return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
            except:
                return ImageFont.load_default()

    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.ImageDraw) -> List[
        str]:
        lines = []
        words = text.split()
        current_line = []

        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            width = bbox[2] - bbox[0]

            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]

        if current_line:
            lines.append(' '.join(current_line))

        return lines

    def _add_logo(self, image: Image.Image):
        if not self.logo_path or not os.path.exists(self.logo_path):
            return

        try:
            logo = Image.open(self.logo_path)
            logo = logo.convert("RGBA")
            logo.thumbnail((self.logo_size, self.logo_size), Image.Resampling.LANCZOS)

            logo_x = self.image_size - self.logo_size - self.logo_margin
            logo_y = self.logo_margin

            if image.mode != 'RGBA':
                image = image.convert('RGBA')

            image.paste(logo, (logo_x, logo_y), logo)
        except Exception as e:
            print(f"Could not add logo: {e}")

    def _split_content_into_slides(self, content: AnnouncementContent) -> List[dict]:
        slides = []

        slides.append({
            'type': 'cover',
            'title': content.title
        })

        full_text = content.body
        details_parts = []

        if content.date:
            details_parts.append(f"Date: {content.date}")
        if content.time:
            details_parts.append(f"Time: {content.time}")
        if content.location:
            details_parts.append(f"Location: {content.location}")

        if details_parts:
            details_text = "\n\n" + "\n".join(details_parts)
            full_text += details_text

        if len(full_text) <= self.max_chars_per_slide:
            slides.append({
                'type': 'content',
                'text': full_text
            })
        else:
            paragraphs = content.body.split('\n\n')
            current_chunk = []
            current_length = 0

            for para in paragraphs:
                para_length = len(para)
                if current_length + para_length > self.max_chars_per_slide and current_chunk:
                    slides.append({
                        'type': 'content',
                        'text': '\n\n'.join(current_chunk)
                    })
                    current_chunk = [para]
                    current_length = para_length
                else:
                    current_chunk.append(para)
                    current_length += para_length

            if current_chunk:
                chunk_text = '\n\n'.join(current_chunk)
                if details_parts:
                    chunk_text += "\n\n" + "\n".join(details_parts)
                slides.append({
                    'type': 'content',
                    'text': chunk_text
                })

        return slides

    def _create_cover_slide(self, title: str, slide_number: Optional[str] = None) -> Image.Image:
        image = Image.new('RGB', (self.image_size, self.image_size), self.bg_color)
        draw = ImageDraw.Draw(image)

        self._add_logo(image)

        title_font = self._get_font(80)

        available_width = self.image_size - (2 * self.margin)
        logo_area_width = self.logo_size + self.logo_margin + 40
        title_max_width = available_width - logo_area_width

        title_lines = self._wrap_text(title, title_font, title_max_width, draw)

        line_height = 100
        total_height = len(title_lines) * line_height
        y = (self.image_size - total_height) // 2

        for line in title_lines:
            draw.text((self.margin, y), line, fill=self.text_color, font=title_font)
            y += line_height

        if slide_number:
            number_font = self._get_font(30)
            draw.text((self.margin, self.image_size - self.margin - 40),
                      slide_number, fill=self.text_color, font=number_font)

        return image

    def _create_content_slide(self, text: str, slide_number: Optional[str] = None) -> Image.Image:
        image = Image.new('RGB', (self.image_size, self.image_size), self.bg_color)
        draw = ImageDraw.Draw(image)

        self._add_logo(image)

        body_font = self._get_font(40)

        available_width = self.image_size - (2 * self.margin)

        start_y = self.margin + 80
        end_y = self.image_size - self.margin - 80

        lines = []
        for paragraph in text.split('\n'):
            if paragraph.strip():
                wrapped = self._wrap_text(paragraph, body_font, available_width, draw)
                lines.extend(wrapped)
                lines.append('')

        if lines and lines[-1] == '':
            lines.pop()

        line_height = 55
        y = start_y

        for line in lines:
            if y + line_height > end_y:
                break
            draw.text((self.margin, y), line, fill=self.text_color, font=body_font)
            y += line_height if line else line_height // 2

        if slide_number:
            number_font = self._get_font(30)
            draw.text((self.margin, self.image_size - self.margin - 40),
                      slide_number, fill=self.text_color, font=number_font)

        return image

    def generate_announcement(self, content: AnnouncementContent, output_dir: str = "output") -> List[str]:
        os.makedirs(output_dir, exist_ok=True)

        slides = self._split_content_into_slides(content)
        total_slides = len(slides)
        output_files = []

        for idx, slide in enumerate(slides, 1):
            slide_number = f"{idx}/{total_slides}" if total_slides > 1 else None

            if slide['type'] == 'cover':
                image = self._create_cover_slide(slide['title'], slide_number)
            else:
                image = self._create_content_slide(slide['text'], slide_number)

            filename = os.path.join(output_dir, f"announcement_{idx}.png")
            image.save(filename)
            output_files.append(filename)
            print(f"Created {filename}")

        return output_files


def main():
    generator = InstagramAnnouncementGenerator(logo_path=None)

    simple_content = AnnouncementContent(
        title="Weekend Run",
        body="Join us for our regular Saturday morning run through the park. All paces welcome.",
        date="Saturday, November 2",
        time="8:00 AM",
        location="City Park Main Entrance"
    )

    print("Generating simple announcement...")
    generator.generate_announcement(simple_content, output_dir="/mnt/user-data/outputs/simple_announcement")

    long_content = AnnouncementContent(
        title="Annual Half Marathon",
        body="""We are excited to announce our annual half marathon event.

This year we have expanded the route to include scenic trails along the waterfront and through historic downtown.

Registration is now open for all club members and guests. Early bird pricing available until November 15.

The event will include pre-race packet pickup, post-race refreshments, and awards ceremony. Professional timing chips will be provided to all participants.

Training runs will be organized every Sunday leading up to the event for those who want to prepare together.""",
        date="December 15, 2025",
        time="7:00 AM Start",
        location="Waterfront Park"
    )

    print("\nGenerating multi-slide announcement...")
    generator.generate_announcement(long_content, output_dir="/mnt/user-data/outputs/multi_slide_announcement")

    print("\nAll announcements generated successfully")


if __name__ == "__main__":
    main()