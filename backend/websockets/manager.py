"""
LifeLink India — WebSocket Manager
====================================
Real-time features:
  - Live donation counter per campaign
  - Real-time campaign progress updates
  - Emergency notifications broadcast
  - User-specific notification delivery
"""

import json
import asyncio
from typing import Dict, Set, Optional
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from loguru import logger

websocket_router = APIRouter()


class ConnectionManager:
    """
    Manages WebSocket connections with room-based broadcasting.
    Rooms: "campaign:{id}", "user:{id}", "admin", "global"
    """

    def __init__(self):
        # room_name -> set of websocket connections
        self.rooms: Dict[str, Set[WebSocket]] = {}
        # websocket -> set of rooms (for cleanup)
        self.connection_rooms: Dict[WebSocket, Set[str]] = {}

    async def connect(self, websocket: WebSocket, room: str) -> None:
        """Accept a WebSocket connection and add to room."""
        await websocket.accept()

        if room not in self.rooms:
            self.rooms[room] = set()

        self.rooms[room].add(websocket)

        if websocket not in self.connection_rooms:
            self.connection_rooms[websocket] = set()
        self.connection_rooms[websocket].add(room)

        room_count = len(self.rooms[room])
        logger.info(f"🔌 WebSocket joined room '{room}' — {room_count} connections")

        # Send room connection confirmation
        await websocket.send_json({
            "type": "connected",
            "room": room,
            "connections_in_room": room_count,
        })

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a WebSocket from all its rooms."""
        rooms_to_clean = self.connection_rooms.pop(websocket, set())
        for room in rooms_to_clean:
            self.rooms.get(room, set()).discard(websocket)
            if not self.rooms.get(room):
                del self.rooms[room]
        logger.info(f"🔌 WebSocket disconnected from rooms: {rooms_to_clean}")

    async def broadcast_to_room(self, room: str, data: dict) -> int:
        """Broadcast a message to all connections in a room. Returns send count."""
        if room not in self.rooms:
            return 0

        connections = self.rooms[room].copy()
        dead_connections = set()
        sent_count = 0

        for websocket in connections:
            try:
                await websocket.send_json(data)
                sent_count += 1
            except Exception:
                dead_connections.add(websocket)

        # Cleanup dead connections
        for dead in dead_connections:
            self.disconnect(dead)

        return sent_count

    async def broadcast_global(self, data: dict) -> None:
        """Broadcast to ALL connected clients."""
        await self.broadcast_to_room("global", data)

    async def send_to_user(self, user_id: str, data: dict) -> bool:
        """Send a message to a specific user's connection."""
        room = f"user:{user_id}"
        count = await self.broadcast_to_room(room, data)
        return count > 0

    async def broadcast_donation_update(
        self,
        campaign_id: str,
        raised_amount: float,
        goal_amount: float,
        donor_count: int,
        donation_amount: float,
        donor_name: Optional[str] = None,
    ) -> None:
        """Broadcast real-time donation update for a campaign."""
        progress = round(raised_amount / goal_amount * 100, 1) if goal_amount > 0 else 0

        data = {
            "type": "donation_update",
            "campaign_id": campaign_id,
            "raised_amount": raised_amount,
            "goal_amount": goal_amount,
            "progress_percentage": progress,
            "donor_count": donor_count,
            "latest_donation": {
                "amount": donation_amount,
                "donor": donor_name or "Anonymous",
            },
        }

        # Broadcast to campaign room and global room
        await asyncio.gather(
            self.broadcast_to_room(f"campaign:{campaign_id}", data),
            self.broadcast_to_room("global", {**data, "type": "global_donation_update"}),
        )

    async def broadcast_emergency(
        self,
        campaign_id: str,
        campaign_title: str,
        patient_disease: str,
        goal_amount: float,
        raised_amount: float,
    ) -> None:
        """Broadcast emergency campaign notification to all users."""
        data = {
            "type": "emergency_broadcast",
            "campaign_id": campaign_id,
            "title": "🚨 EMERGENCY CASE NEEDS YOUR HELP",
            "campaign_title": campaign_title,
            "disease": patient_disease,
            "goal_amount": goal_amount,
            "raised_amount": raised_amount,
            "remaining": goal_amount - raised_amount,
            "quick_donate_amounts": [1, 5, 10, 50, 100],
            "message": f"A patient urgently needs ₹{goal_amount:,.0f} for {patient_disease} treatment.",
        }
        await self.broadcast_global(data)

    def get_stats(self) -> dict:
        """Return current connection statistics."""
        return {
            "total_rooms": len(self.rooms),
            "total_connections": sum(len(conns) for conns in self.rooms.values()),
            "rooms": {
                room: len(conns)
                for room, conns in self.rooms.items()
            }
        }


# Global manager instance
manager = ConnectionManager()


# ─── WebSocket Endpoints ──────────────────────────────────
@websocket_router.websocket("/ws/campaign/{campaign_id}")
async def campaign_websocket(websocket: WebSocket, campaign_id: str):
    """
    WebSocket endpoint for real-time campaign donation updates.
    Frontend subscribes to this for live progress bars.
    """
    await manager.connect(websocket, f"campaign:{campaign_id}")
    try:
        while True:
            # Keep connection alive — listen for pings from client
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@websocket_router.websocket("/ws/user/{user_id}")
async def user_websocket(websocket: WebSocket, user_id: str):
    """
    WebSocket endpoint for user-specific notifications.
    """
    await manager.connect(websocket, f"user:{user_id}")
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@websocket_router.websocket("/ws/global")
async def global_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for global platform updates.
    Emergency broadcasts, leaderboard updates, etc.
    """
    await manager.connect(websocket, "global")
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@websocket_router.websocket("/ws/admin")
async def admin_websocket(websocket: WebSocket):
    """
    WebSocket for admin real-time monitoring dashboard.
    """
    await manager.connect(websocket, "admin")
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
            elif data.get("type") == "get_stats":
                await websocket.send_json({
                    "type": "stats",
                    "data": manager.get_stats()
                })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
