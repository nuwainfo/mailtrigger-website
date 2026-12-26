"""Geometry of the route map that explains MailTrigger on the home page."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MapLine:
    station: str
    color: str
    path: str
    x: int
    y: int


@dataclass(frozen=True)
class MapLayout:
    name: str
    width: int
    height: int
    hubX: int
    hubY: int
    inbound: str
    labelOffset: int
    lines: tuple


class RouteMap:
    """Lays out one inbound line and one coloured line per destination, for wide and tall screens."""

    STATIONS = (('chat', 'teal'), ('forward', 'blue'), ('reply', 'violet'), ('system', 'crimson'), ('log', 'orange'))
    LINE_GAP = 13
    CORNER = 16

    @classmethod
    def _offset(cls, index):
        return (index - len(cls.STATIONS) // 2) * cls.LINE_GAP

    @classmethod
    def _fanOutPath(cls, startX, startY, bendX, endX, endY):
        """Run straight, climb or descend at 45 degrees, then run straight to the station."""
        rise = endY - startY
        if rise == 0:
            return f'M{startX} {startY}H{endX}'

        direction = 1 if rise > 0 else -1
        run = abs(rise)
        corner = cls.CORNER
        diagonal = corner * 0.7

        return (
            f'M{startX} {startY}H{bendX - corner}'
            f'Q{bendX} {startY} {bendX + diagonal} {startY + direction * diagonal}'
            f'L{bendX + run - diagonal} {endY - direction * diagonal}'
            f'Q{bendX + run} {endY} {bendX + run + corner} {endY}H{endX}'
        )

    @classmethod
    def _turnOffPath(cls, startX, startY, endX, endY):
        """Run down, then turn right to the station."""
        corner = cls.CORNER

        return f'M{startX} {startY}V{endY - corner}Q{startX} {endY} {startX + corner} {endY}H{endX}'

    @classmethod
    def wide(cls):
        hubX, hubY, stationX = 400, 166, 780
        lines = []

        for index, (station, color) in enumerate(cls.STATIONS):
            offset = cls._offset(index)
            y = hubY + (index - len(cls.STATIONS) // 2) * 66
            bendX = 560 - abs(offset) * 2

            path = cls._fanOutPath(hubX, hubY + offset, bendX, stationX, y)
            lines.append(MapLine(station, color, path, stationX, y))

        return MapLayout('wide', 1180, 332, hubX, hubY, f'M0 {hubY}H{hubX}', 30, tuple(lines))

    @classmethod
    def tall(cls):
        hubX, hubY, stationX = 56, 104, 122
        lines = []

        for index, (station, color) in enumerate(cls.STATIONS):
            y = 214 + index * 74
            path = cls._turnOffPath(hubX - cls._offset(index), hubY, stationX, y)
            lines.append(MapLine(station, color, path, stationX, y))

        return MapLayout('tall', 360, 550, hubX, hubY, f'M{hubX} 0V{hubY}', 26, tuple(lines))

    @classmethod
    def layouts(cls):
        return cls.wide(), cls.tall()
