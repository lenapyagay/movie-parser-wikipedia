import scrapy
from ..items import MovieParserItem

def clean_value(value):
    """Очистка значения: убирает лишние пробелы, цифры, скобки"""
    if not value:
        return None
    
    if isinstance(value, list):
        value = ', '.join([v.strip() for v in value if v.strip() and not v.strip().isdigit()])
    else:
        value = value.strip()

    value = value.replace('[', '').replace(']', '')

    value = ' '.join([part for part in value.split() if not part.isdigit()])
    return value.strip() or None

class FilmWikiSpider(scrapy.Spider):
    name = 'movies_spider'
    start_urls = ['https://ru.wikipedia.org/wiki/Категория:Фильмы_2012_года']

    def parse(self, response):
        film_links = response.css('#mw-pages .mw-category a::attr(href)').getall()
        for link in film_links:
            yield response.follow(link, callback=self.parse_film)


    def parse_film(self, response):
        item = MovieParserItem()

        print('URL:', response.url)
        
        # Название
        title = response.css('h1.firstHeading span.mw-page-title-main::text').get()
        
        if not title:
             title = response.css('h1.firstHeading::text').get()
             
        item['title'] = clean_value(title)

        # Год
        year = response.css('span.dtstart::text').get()
        if not year:
             year = response.xpath('//th[contains(text(),"Год")]/following-sibling::td//text()').re_first(r'\d{4}')
             
        item['year'] = year

        # Жанр
        genres = response.xpath('//span[@data-wikidata-property-id="P136"]//a/text()').getall()
        item['genre'] = clean_value(genres)

        # Директор

        directors = response.xpath('//span[@data-wikidata-property-id="P57"]//a/text()').getall()
        if not directors:
            directors = response.xpath('//th[contains(text(),"Режисс")]/following-sibling::td//a/text()').getall()

        item['director'] = clean_value(directors)
        
        # Страна
        countries = response.xpath('//th[contains(text(), "Страна") or contains(text(), "Страны")]/following-sibling::td//text()').getall()
        item['country'] = clean_value(countries)
        
        yield item
