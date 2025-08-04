from enum import Enum
from typing import Any, Iterable, List, Literal, Optional, Union


def join(*strings: str, sep=" "):
    return sep.join(strings)


class TableChar(Enum):
    """
    ```
    │ ─ ┌ ┬ ┐ ├ ┼ ┤ └ ┴ ┘
    ```
    """

    VERTICAL = "│"
    HORIZONTAL = "─"
    TOP_LEFT = "┌"
    TOP_MIDDLE = "┬"
    TOP_RIGHT = "┐"
    CENTER_LEFT = "├"
    CENTER = "┼"
    CENTER_RIGHT = "┤"
    BOTTOM_LEFT = "└"
    BOTTOM_MIDDLE = "┴"
    BOTTOM_RIGHT = "┘"

    def __str__(self):
        return self.value


class TableColumn:
    def __init__(
        self,
        *,
        rows: Iterable[Any],
        label: Optional[Any] = None,
        alignment: Literal["left", "right", "center"],
        padding=2,
    ):
        self.rows = [str(row) for row in rows]

        self.label = None
        if label is not None:
            self.label = str(label)

        self.alignment = alignment
        self.padding = padding

    def __repr__(self):
        delimited_rows = ", ".join(self.rows)

        if self.label is not None:
            return f"TableColumn({self.label}: {delimited_rows})"

        return f"TableColumn({delimited_rows})"

    def __getitem__(self, key):
        for idx, item in enumerate(self.rows):
            if idx == key:
                return item

        return None

    def __pad_string(
        self,
        string: str,
    ):
        if self.alignment == "left":
            return string.ljust(self.width)

        if self.alignment == "right":
            return string.rjust(self.width)

        if self.alignment == "center":
            return string.center(self.width)

        raise ValueError("Unsupported alignment")

    def get_padded_item(
        self,
        *,
        key: Union[int, Literal["label"]],
    ):
        item = None
        if key == "label":
            item = self.label
        else:
            for idx, row in enumerate(self.rows):
                if idx == key:
                    item = row

        if item is None:
            raise ValueError("Item not found")

        item = self.__pad_string(item)

        return item

    @property
    def longest_item(self):
        return max([*self.rows, self.label or ""], key=len)

    @property
    def width(self):
        return len(self.longest_item)


class TableLine:
    @classmethod
    def full_width(
        cls,
        *,
        left: TableChar,
        horizontal: TableChar,
        intersection: TableChar,
        right: TableChar,
        horizontal_widths: Iterable[int],
    ):
        line = join(
            str(left),
            join(
                *(str(horizontal) * width for width in horizontal_widths),
                sep=str(intersection),
            ),
            str(right),
            sep="",
        )

        return line

    @classmethod
    def combined(cls, padded_items_iter: Iterable[str]):
        line = join(
            str(TableChar.VERTICAL),
            join(
                *padded_items_iter,
                sep=f" {TableChar.VERTICAL} ",
            ),
            str(TableChar.VERTICAL),
            sep=" ",
        )

        return line


class Table:
    def __init__(
        self,
        rows: List[List[Any]],
        labels: Optional[List[Any]] = None,
        centered: bool = False,
    ):
        self.rows = rows
        self.labels = labels

        self.columns = [*zip(*rows)]
        self.column_objs = [
            TableColumn(
                rows=column, label=label, alignment="center" if centered else "left"
            )
            for column, label in zip(self.columns, self.__column_obj_labels)
        ]
        self.__horizontal_line_widths = [
            column.width + column.padding for column in self.column_objs
        ]

    def __str__(self):
        return join(*self.__generate_lines(), sep="\n")

    def __generate_lines(self):
        yield self.top_line

        if self.labels is not None:
            yield self.label_line
            yield self.label_bottom_line

        yield from self.row_lines

        yield self.bottom_line

    @property
    def __column_obj_labels(self):
        if self.labels is None:
            return [None] * len(self.columns)

        return [str(label) for label in self.labels]

    @property
    def top_line(self):
        return TableLine.full_width(
            left=TableChar.TOP_LEFT,
            horizontal=TableChar.HORIZONTAL,
            intersection=TableChar.TOP_MIDDLE,
            right=TableChar.TOP_RIGHT,
            horizontal_widths=self.__horizontal_line_widths,
        )

    @property
    def bottom_line(self):
        return TableLine.full_width(
            left=TableChar.BOTTOM_LEFT,
            horizontal=TableChar.HORIZONTAL,
            intersection=TableChar.BOTTOM_MIDDLE,
            right=TableChar.BOTTOM_RIGHT,
            horizontal_widths=self.__horizontal_line_widths,
        )

    @property
    def label_bottom_line(self):
        return TableLine.full_width(
            left=TableChar.CENTER_LEFT,
            horizontal=TableChar.HORIZONTAL,
            intersection=TableChar.CENTER,
            right=TableChar.CENTER_RIGHT,
            horizontal_widths=self.__horizontal_line_widths,
        )

    @property
    def label_line(self):
        return TableLine.combined(
            column.get_padded_item(key="label") for column in self.column_objs
        )

    @property
    def row_lines(self):
        for row_idx, _ in enumerate(self.rows):
            yield TableLine.combined(
                column.get_padded_item(key=row_idx) for column in self.column_objs
            )


def make_table(
    rows: List[List[Any]], labels: Optional[List[Any]] = None, centered: bool = False
) -> str:
    """
    :param rows: 2D list containing objects that have a single-line representation (via `str`).
    All rows must be of the same length.
    :param labels: List containing the column labels. If present, the length must equal to that of each row.
    :param centered: If the items should be aligned to the center, else they are left aligned.
    :return: A table representing the rows passed in.
    """

    table = Table(rows, labels, centered)

    return str(table)


def example1():
    """
    ```
    ┌────────────┐
    │ Lemon      │
    │ Sebastiaan │
    │ KutieKatj9 │
    │ Jake       │
    │ Not Joe    │
    └────────────┘
    ```
    """

    table = make_table(
        rows=[["Lemon"], ["Sebastiaan"], ["KutieKatj9"], ["Jake"], ["Not Joe"]],
        # labels=["HAHAHAHAHAHAHAHAHAHA", "WHAT"],
    )

    print(table)


def example2():
    """
    ```
    ┌────────────┬───────────┬─────────┐
    │ User       │ Messages  │ Role    │
    ├────────────┼───────────┼─────────┤
    │ Lemon      │ 183285    │ Owner   │
    │ Sebastiaan │ 183285.1  │ Owner   │
    │ KutieKatj  │ 15000     │ Admin   │
    │ Jake       │ MoreThanU │ Helper  │
    │ Joe        │ -12       │ Idk Tbh │
    └────────────┴───────────┴─────────┘
    ```
    """

    table = make_table(
        rows=[
            ["Lemon", 18_3285, "Owner"],
            ["Sebastiaan", 18_3285.1, "Owner"],
            ["KutieKatj", 15_000, "Admin"],
            ["Jake", "MoreThanU", "Helper"],
            ["Joe", -12, "Idk Tbh"],
        ],
        labels=["User", "Messages", "Role"],
    )

    print(table)


def example3():
    """
    ```
    ┌──────────────┬───────────┐
    │     Name     │ Duckiness │
    ├──────────────┼───────────┤
    │ Ducky Yellow │     3     │
    │  Ducky Dave  │    12     │
    │  Ducky Tube  │     7     │
    │ Ducky Lemon  │     1     │
    └──────────────┴───────────┘
    ```
    """

    table = make_table(
        rows=[
            ["Ducky Yellow", 3],
            ["Ducky Dave", 12],
            ["Ducky Tube", 7],
            ["Ducky Lemon", 1],
        ],
        labels=["Name", "Duckiness"],
        centered=True,
    )

    print(table)


if __name__ == "__main__":
    example1()
    example2()
    example3()
