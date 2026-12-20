"""Sensoren je Pool."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN

# key -> (Name, Einheit, device_class, Icon)
MEASURES = {
    "temperature": ("Temperatur", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE, None),
    "ph": ("pH", None, None, "mdi:ph"),
    "orp": ("Redox (ORP)", "mV", None, "mdi:flash"),
    "conductivity": ("Leitfähigkeit", "µS/cm", None, "mdi:water-percent"),
    "salinity": ("Salzgehalt", "g/l", None, "mdi:shaker-outline"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    coord = hass.data[DOMAIN][entry.entry_id]
    ents = []
    for pid, pool in coord.data.items():
        for key in MEASURES:
            if key in pool["data"]:
                ents.append(PoolMeasure(coord, pid, key))
        ents.append(PoolLastMeasure(coord, pid))
    async_add_entities(ents)


class _Base(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coord, pid):
        super().__init__(coord)
        self._pid = pid

    @property
    def _pool(self):
        return (self.coordinator.data or {}).get(self._pid)

    @property
    def device_info(self):
        p = self._pool or {}
        return DeviceInfo(
            identifiers={(DOMAIN, self._pid)},
            name=f"Blue Riiot {p.get('name', 'Pool')}",
            manufacturer="Blue Riiot",
            model="Blue Connect",
            serial_number=p.get("serial"),
        )


class PoolMeasure(_Base, SensorEntity):
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coord, pid, key):
        super().__init__(coord, pid)
        self._key = key
        name, unit, dc, icon = MEASURES[key]
        self._attr_name = name
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dc
        self._attr_icon = icon
        self._attr_unique_id = f"{pid}_{key}"

    @property
    def _m(self):
        return (self._pool or {}).get("data", {}).get(self._key)

    @property
    def available(self):
        m = self._m
        return super().available and m is not None and not m.get("expired")

    @property
    def native_value(self):
        m = self._m
        return None if m is None else m.get("value")

    @property
    def extra_state_attributes(self):
        m = self._m or {}
        return {k: m.get(k) for k in ("trend", "ok_min", "ok_max", "warning_low", "warning_high", "timestamp", "expired")}


class PoolLastMeasure(_Base, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_name = "Letzte Messung"
    _attr_icon = "mdi:clock-check-outline"

    def __init__(self, coord, pid):
        super().__init__(coord, pid)
        self._attr_unique_id = f"{pid}_last_measure"

    @property
    def native_value(self):
        ts = (self._pool or {}).get("last")
        return dt_util.parse_datetime(ts) if ts else None
