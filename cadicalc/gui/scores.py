"""Score-related bridges for the GUI.

This module contains bridge classes related to score calculation.
"""

import logging

from PySide6.QtCore import QObject, Slot

from .. import logic
from ..patient import Patient
from .core import Bridge
from .models import ScoreBridge


class ChadsVascBridge(Bridge, QObject):
    """The bridge for the CHA₂DS₂-VASc score."""

    @Slot(Patient)  # type: ignore
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the CHA₂DS₂-VASc score."""
        logging.debug("Calculating CHA₂DS₂-VASc Score")

        score = logic.chads_vasc(patient.get_chads_vasc_params())
        logging.debug(f"CHA₂DS₂-VASc Score: {score}")


class BcnBioBridge(Bridge, QObject):
    """The bridge for the BCN-BIO score."""

    @Slot(Patient)  # type: ignore
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the BCN-BIO score."""
        logging.debug("Calculating BCN-BIO Score")
        score = logic.bcn_bio(patient.get_bcn_bio_params(), 1)
        logging.debug(f"BCN-BIO Score: {score}")


class SmartBridge(Bridge, QObject):
    """The bridge for the SMART score."""

    @Slot(Patient)  # type: ignore
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the SMART score."""
        logging.debug("Calculating SMART Score")
        score = logic.smart(patient.get_smart_params())
        logging.debug(f"SMART Score: {score}")


class Smart2Bridge(Bridge, QObject):
    """The bridge for the SMART-2 score."""

    @Slot(Patient)  # type: ignore
    def calculateScore(self, patient: Patient) -> None:
        """Calculate the SMART-2 score."""
        logging.debug("Calculating SMART-2 Score")
        score = logic.smart2(patient)
        logging.debug(f"SMART-2 Score: {score}")
