import datetime
import os

from outwiker.core.application import Application
from outwiker.core.hashcalculator import SimpleHashCalculator
from outwiker.core.tree import WikiPage
from outwiker.tests.utils import copy_test_files_to_attachments


def set_file_times(file_path, new_datetime):
    stat = os.stat(file_path)
    atime = stat.st_atime
    mtime = new_datetime.timestamp()
    os.utime(file_path, times=(atime, mtime))


def test_default_watchments_attachments(
    application: Application, single_text_page: WikiPage
):
    hash_calculator = SimpleHashCalculator(application)
    watched_attachments = hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == []


def test_add_empty_list(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    hash_calculator.addWatchAttachments(single_text_page, [])
    watched_attachments = hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == []


def test_add_single_file(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    hash_calculator.addWatchAttachments(single_text_page, ["image.png"])
    watched_attachments = hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == ["image.png"]


def test_add_two_files(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    hash_calculator.addWatchAttachments(
        single_text_page, ["image.png", "dirname/file.txt"]
    )
    watched_attachments = hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == ["image.png", "dirname/file.txt"]


def test_add_two_files_two_steps(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    hash_calculator.addWatchAttachments(single_text_page, ["image.png"])
    hash_calculator.addWatchAttachments(single_text_page, ["dirname/file.txt"])
    watched_attachments = hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == ["image.png", "dirname/file.txt"]


def test_add_two_files_separate_calculators(
    application: Application, single_text_page: WikiPage
):
    hash_calculator = SimpleHashCalculator(application)
    hash_calculator.addWatchAttachments(
        single_text_page, ["image.png", "dirname/file.txt"]
    )

    new_hash_calculator = SimpleHashCalculator(application)
    watched_attachments = new_hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == ["image.png", "dirname/file.txt"]


def test_add_two_files_many_calculators(
    application: Application, single_text_page: WikiPage
):
    first_hash_calculator = SimpleHashCalculator(application)
    first_hash_calculator.addWatchAttachments(single_text_page, ["image.png"])

    second_hash_calculator = SimpleHashCalculator(application)
    second_hash_calculator.addWatchAttachments(single_text_page, ["dirname/file.txt"])

    new_hash_calculator = SimpleHashCalculator(application)
    watched_attachments = new_hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == ["image.png", "dirname/file.txt"]


def test_clear(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    hash_calculator.addWatchAttachments(single_text_page, ["image.png"])
    hash_calculator.addWatchAttachments(single_text_page, ["dirname/file.txt"])
    hash_calculator.clearWatchAttachments(single_text_page)
    watched_attachments = hash_calculator.getWatchAttachments(single_text_page)
    assert watched_attachments == []


def test_files_dont_exist(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)

    hash_1 = hash_calculator.getHash(single_text_page)

    hash_calculator.addWatchAttachments(single_text_page, ["image.png"])
    hash_2 = hash_calculator.getHash(single_text_page)

    hash_calculator.addWatchAttachments(single_text_page, ["dirname/file.txt"])
    hash_3 = hash_calculator.getHash(single_text_page)

    assert hash_1 != hash_2
    assert hash_1 != hash_3
    assert hash_2 != hash_3


def test_attachments_dont_watch(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    hash_1 = hash_calculator.getHash(single_text_page)

    hash_calculator.addWatchAttachments(single_text_page, ["image.png"])
    hash_2 = hash_calculator.getHash(single_text_page)

    copy_test_files_to_attachments(single_text_page, ["image.png"])
    hash_3 = hash_calculator.getHash(single_text_page)

    assert hash_1 != hash_2
    assert hash_1 != hash_3
    assert hash_2 != hash_3


def test_change_attach_datetime(application: Application, single_text_page: WikiPage):
    hash_calculator = SimpleHashCalculator(application)
    attach_files = copy_test_files_to_attachments(single_text_page, ["image.png"])
    hash_calculator.addWatchAttachments(single_text_page, ["image.png"])
    hash_1 = hash_calculator.getHash(single_text_page)

    set_file_times(attach_files[0], datetime.datetime(2026, 7, 11))
    hash_2 = hash_calculator.getHash(single_text_page)

    assert hash_1 != hash_2
