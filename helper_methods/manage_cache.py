import json
import os

CACHE_FOLDER = "cache/"

def save_scroll_position(event=None, name=None, tree=None):
    if name and tree is not None:
        """Save the Treeview scroll position to a JSON cache file."""
        scroll_position = {
            "yview": tree.yview(),
            "xview": tree.xview(),
        }
        create_path(path=CACHE_FOLDER)
        with open(f"{CACHE_FOLDER}/{name}_scroll_cache.json", "w") as f:
            json.dump(scroll_position, f)
    
def load_scroll_position(tree=None, name=None):
    """Load and restore the Treeview scroll position from cache."""
    if tree and name is not None:
        try:
            create_path(path=CACHE_FOLDER)
            with open(f"{CACHE_FOLDER}/{name}_scroll_cache.json", "r") as f:
                scroll_position = json.load(f)
            # Set the scrollbar to the cached position
            tree.yview_moveto(scroll_position["yview"][0])
            tree.xview_moveto(scroll_position["xview"][0])
        except FileNotFoundError:
            pass  # No cache file yet

def save_extra_pays(extra_pays):
    with open(f"{CACHE_FOLDER}/extra_pays_amount_prefix.json", "w") as f:
        json.dump(extra_pays, f)

def load_extra_pays():
    try:
        with open(f"{CACHE_FOLDER}/extra_pays_amount_prefix.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    
def create_path(path):
    """
    Creates the directories based on the provided path if they don't exist.
    """
    directory_path = os.path.dirname(path)
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)