"""FastMCP server with YouTube Music tools."""

from mcp.server.fastmcp import FastMCP

from ytmusic_mcp.auth import get_client, auth_status, is_authenticated, BROWSER_JSON, CONFIG_DIR

mcp = FastMCP("YouTube Music")


# ---------------------------------------------------------------------------
# Tool: search
# ---------------------------------------------------------------------------

@mcp.tool()
def search(query: str, filter: str = "songs", limit: int = 10) -> list[dict]:
    """Search YouTube Music catalog.

    Args:
        query: Search query string (e.g. "Wipe Out The Surfaris")
        filter: One of: songs, videos, albums, artists, playlists. Default: songs
        limit: Max results to return (default 10)

    Returns:
        List of results with titles, artists, videoIds/browseIds.
    """
    yt = get_client()
    results = yt.search(query, filter=filter, limit=limit)

    out = []
    for item in results[:limit]:
        entry = {
            "title": item.get("title"),
            "resultType": item.get("resultType"),
        }

        # Artists
        artists = item.get("artists")
        if artists:
            entry["artists"] = [a.get("name") for a in artists if a.get("name")]

        # IDs depending on type
        if item.get("videoId"):
            entry["videoId"] = item["videoId"]
        if item.get("browseId"):
            entry["browseId"] = item["browseId"]
        if item.get("playlistId"):
            entry["playlistId"] = item["playlistId"]

        # Album info for songs
        album = item.get("album")
        if album:
            entry["album"] = album.get("name")

        # Duration
        if item.get("duration"):
            entry["duration"] = item["duration"]

        out.append(entry)

    return out


# ---------------------------------------------------------------------------
# Tool: playlist
# ---------------------------------------------------------------------------

@mcp.tool()
def playlist(
    action: str,
    title: str | None = None,
    description: str | None = None,
    playlist_id: str | None = None,
    video_ids: list[str] | None = None,
    limit: int = 25,
) -> dict:
    """Manage YouTube Music playlists.

    Args:
        action: One of: list, create, add, tracks, delete
        title: Playlist title (for create)
        description: Playlist description (for create)
        playlist_id: Playlist ID (for add, tracks, delete)
        video_ids: List of video IDs to add (for add)
        limit: Max playlists/tracks to return (for list/tracks)

    Actions:
        list    - List user's playlists. Returns titles and IDs.
        create  - Create a new playlist. Requires title.
        add     - Add tracks to a playlist. Requires playlist_id and video_ids.
        tracks  - Get tracks in a playlist. Requires playlist_id.
        delete  - Delete a playlist. Requires playlist_id.
    """
    yt = get_client()

    if action == "list":
        playlists = yt.get_library_playlists(limit=limit)
        return {
            "action": "list",
            "count": len(playlists),
            "playlists": [
                {
                    "playlistId": p.get("playlistId"),
                    "title": p.get("title"),
                    "count": p.get("count"),
                }
                for p in playlists
            ],
        }

    elif action == "create":
        if not title:
            return {"error": "title is required for create action"}
        playlist_id = yt.create_playlist(
            title=title,
            description=description or "",
            privacy_status="PRIVATE",
        )
        return {
            "action": "create",
            "playlistId": playlist_id,
            "title": title,
        }

    elif action == "add":
        if not playlist_id:
            return {"error": "playlist_id is required for add action"}
        if not video_ids:
            return {"error": "video_ids is required for add action"}
        result = yt.add_playlist_items(
            playlistId=playlist_id,
            videoIds=video_ids,
            duplicates=False,
        )
        return {
            "action": "add",
            "playlistId": playlist_id,
            "added": len(video_ids),
            "status": result.get("status", "unknown") if isinstance(result, dict) else "ok",
        }

    elif action == "tracks":
        if not playlist_id:
            return {"error": "playlist_id is required for tracks action"}
        pl = yt.get_playlist(playlistId=playlist_id, limit=limit)
        tracks = pl.get("tracks", [])
        return {
            "action": "tracks",
            "playlistId": playlist_id,
            "title": pl.get("title"),
            "count": len(tracks),
            "tracks": [
                {
                    "videoId": t.get("videoId"),
                    "title": t.get("title"),
                    "artists": [a.get("name") for a in (t.get("artists") or [])],
                    "duration": t.get("duration"),
                }
                for t in tracks[:limit]
            ],
        }

    elif action == "delete":
        if not playlist_id:
            return {"error": "playlist_id is required for delete action"}
        result = yt.delete_playlist(playlistId=playlist_id)
        return {
            "action": "delete",
            "playlistId": playlist_id,
            "status": result.get("status", "unknown") if isinstance(result, dict) else "ok",
        }

    else:
        return {"error": f"Unknown action: {action}. Use: list, create, add, tracks, delete"}


# ---------------------------------------------------------------------------
# Tool: config
# ---------------------------------------------------------------------------

@mcp.tool()
def config(action: str = "info") -> dict:
    """Get YouTube Music MCP configuration and auth status.

    Args:
        action: One of: info, auth_status

    Actions:
        info        - Show config directory and auth file paths
        auth_status - Check if authenticated and test connection
    """
    if action == "auth_status":
        return auth_status()

    elif action == "info":
        return {
            "config_dir": str(CONFIG_DIR),
            "auth_file": str(BROWSER_JSON),
            "authenticated": is_authenticated(),
        }

    else:
        return {"error": f"Unknown action: {action}. Use: info, auth_status"}


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
