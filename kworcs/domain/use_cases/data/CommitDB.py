from dataclasses import dataclass

from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator


@dataclass(frozen=True)
class CommitDB:
    repo_mediator : RepoMediator

    def execute(self):
        self.repo_mediator.commit()