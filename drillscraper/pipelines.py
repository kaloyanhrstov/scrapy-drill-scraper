from itemadapter import ItemAdapter


class DrillscraperPipeline:
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        adapter["title"] = adapter.get("title", "").strip()
        adapter.setdefault("specs_table", {})
        adapter.setdefault("availability", [])
        adapter.setdefault("images", [])

        # remove duplicate images
        adapter["images"] = list(dict.fromkeys(adapter["images"]))

        return item