"""Bazaar AI — Pydantic schemas for city, product, and data endpoints."""

from __future__ import annotations

from pydantic import BaseModel


class City(BaseModel):
    name: str
    province: str
    population_m: float
    lat: float
    lon: float


class Product(BaseModel):
    name: str
    category: str
    unit: str


class ProductGroup(BaseModel):
    category: str
    products: list[Product]


class BusinessType(BaseModel):
    name: str
    icon: str


class HeatmapCell(BaseModel):
    city: str
    product: str
    demand_level: float
    demand_label: str


class HeatmapData(BaseModel):
    cities: list[str]
    products: list[str]
    data: list[HeatmapCell]


class HistoryPoint(BaseModel):
    year: int
    month: int
    demand_level: float
    price_pkr: float
    demand_label: str = ""


class TopProduct(BaseModel):
    product: str
    category: str
    avg_demand: float
