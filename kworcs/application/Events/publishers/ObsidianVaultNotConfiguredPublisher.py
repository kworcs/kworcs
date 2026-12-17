from dataclasses import dataclass

from kworcs.application.Events.ObsidianVaultNotConfigured import ObsidianVaultNotConfigured
from kworcs.infrastructure.events.EventBus import EventBus

@dataclass(frozen=True)
class ObsidianVaultNotConfiguredPublisher:
    event_bus: EventBus
    def publish(self): self.event_bus.publish(ObsidianVaultNotConfigured())