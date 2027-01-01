"""Tests for WMI Common Information Model (CIM) repository files."""

import hashlib
import io
import os
import struct
import sys
import tempfile
import unittest

from dtformats import errors
from dtformats import wmi_repository

from tests import data_format as data_format_test
from tests import test_lib

# TODO: add tests for IndexBinaryTreePage
# TODO: add tests for ObjectRecord
# TODO: add tests for ObjectsDataPage


class IndexBinaryTreeFileTest(test_lib.BaseTestCase):
    """Index binary-tree (Index.btr) file tests."""

    # pylint: disable=protected-access

    # TODO: add tests for _DebugPrintPageBody

    # TODO: add tests for _GetPage
    # TODO: add tests for _ReadPage
    # TODO: add tests for _ReadPageKeyData
    # TODO: add tests for _ReadPageValueData
    # TODO: add tests for _ReadSubPages
    # TODO: add tests for GetFirstMappedPage
    # TODO: add tests for GetMappedPage
    # TODO: add tests for GetRootPage

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        test_file_path = self._GetTestFilePath(["cim", "INDEX.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.IndexBinaryTreeFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cim", "INDEX.BTR"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

        test_file.Close()


class MappingFileTest(test_lib.BaseTestCase):
    """Mappings (*.map) file tests."""

    # pylint: disable=protected-access

    # TODO: add tests _DebugPrintMappingTable
    # TODO: add tests _DebugPrintUnknownTable

    def testReadFileFooter(self):
        """Tests the _ReadFileFooter function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.MappingFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cim", "INDEX.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            file_object.seek(-4, os.SEEK_END)

            test_file._ReadFileFooter(file_object)

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.MappingFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cim", "INDEX.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadFileHeader(file_object, format_version=1)

    def testReadMappingTable(self):
        """Tests the _ReadMappingTable function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.MappingFile(output_writer=output_writer)
        test_file.format_version = 1

        test_file_path = self._GetTestFilePath(["cim", "INDEX.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            file_object.seek(12, os.SEEK_SET)

            test_file._ReadMappingTable(file_object)

    def testReadUnknownTable(self):
        """Tests the _ReadUnknownTable function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.MappingFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cim", "INDEX.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            file_object.seek(572, os.SEEK_SET)

            test_file._ReadUnknownTable(file_object)

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.MappingFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cim", "INDEX.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

        test_file.Close()


class ObjectsDataFileTest(test_lib.BaseTestCase):
    """Index binary-tree (Index.btr) file tests."""

    # TODO: add tests _GetKeyValues
    # TODO: add tests _GetPage
    # TODO: add tests _ReadPage
    # TODO: add tests GetMappedPage
    # TODO: add tests GetObjectRecordByKey

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        test_file_path = self._GetTestFilePath(["cim", "OBJECTS.MAP"])
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.ObjectsDataFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cim", "OBJECTS.DATA"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class CIMRepositoryTest(test_lib.BaseTestCase):
    """CIM repository tests."""

    @unittest.skipIf(sys.platform.startswith("win"), "Windows not supported")
    def testOpenAndClose(self):
        """Tests the Open and Close functions."""
        test_directory_path = self._GetTestFilePath(["cim"])
        self._SkipIfPathNotExists(test_directory_path)

        test_repository = wmi_repository.CIMRepository()

        test_repository.Open(test_directory_path)

        try:
            self.assertIsNotNone(test_repository.format_version)
        finally:
            test_repository.Close()


def _CreateCIMString(string):
    """Creates a CIM string.

    Args:
      string (str): string.

    Returns:
      bytes: CIM string data.
    """
    return b"\x00" + string.encode("cp1252") + b"\x00"


def _CreateBlock(data):
    """Creates a block that starts with its size.

    Args:
      data (bytes): data of the block.

    Returns:
      bytes: block data.
    """
    return struct.pack("<I", len(data) + 4) + data


def _CreateClassDefinitionBlock(name, properties=(), super_class_name=None):
    """Creates a class definition block.

    Args:
      name (str): name of the class.
      properties (Optional[list[tuple[str, int, int, str]]]): name, value data type,
          value data offset and type qualifier per property.
      super_class_name (Optional[str]): name of the parent class.

    Returns:
      bytes: class definition block.
    """
    values_data = bytearray(_CreateCIMString(name))

    def AppendValue(data):
        """Appends a value to the values data.

        Args:
          data (bytes): value data.

        Returns:
          int: offset of the value in the values data.
        """
        offset = len(values_data)
        values_data.extend(data)
        return offset

    descriptors = b""
    for index, (property_name, data_type, offset, type_qualifier) in enumerate(
        properties
    ):
        name_offset = AppendValue(_CreateCIMString(property_name))
        value_offset = AppendValue(_CreateCIMString(type_qualifier))
        # The qualifier name 10 is the predefined name "type".
        qualifier = struct.pack("<IBII", 0x8000000A, 0, 8, value_offset)
        definition_offset = AppendValue(
            struct.pack("<IHII", data_type, index, offset, 0) + _CreateBlock(qualifier)
        )
        descriptors += struct.pack("<II", name_offset, definition_offset)

    super_class_data = b""
    if super_class_name:
        super_class_data = _CreateCIMString(super_class_name)

    return b"".join(
        [
            struct.pack("<BII", 0, 0, 0),
            _CreateBlock(super_class_data),
            _CreateBlock(b""),
            struct.pack("<I", len(properties)),
            descriptors,
            struct.pack("<I", len(values_data)),
            bytes(values_data),
        ]
    )


def _CreateInstanceBlock(class_name, name=None):
    """Creates an instance block of a class with an optional Name property.

    Args:
      class_name (str): name of the class.
      name (Optional[str]): value of the Name property.

    Returns:
      bytes: instance block.
    """
    values_data = _CreateCIMString(class_name)
    state_bits = b""
    property_data = b""
    if name is not None:
        state_bits = b"\x00"
        property_data = struct.pack("<I", len(values_data))
        values_data += _CreateCIMString(name)

    return b"".join(
        [
            struct.pack("<IB", 0, 0),
            state_bits,
            property_data,
            _CreateBlock(b""),
            # There is no dynamic data.
            b"\x01",
            struct.pack("<I", 0),
            values_data,
        ]
    )


_NAME_PROPERTY = [("Name", 0x00000008, 0, "string")]

_FOOTER = bytes(12)


def _CreateRepositoryFile(
    nodes, system_class_node, root_namespace_node, bin_size=0x100000
):
    """Creates a CIM repository (cim.rep) file.

    Args:
      nodes (list[tuple[str, function]]): name and a function that creates the
          node data from the offsets per node name.
      system_class_node (str): name of the system class node.
      root_namespace_node (str): name of the root namespace node.
      bin_size (Optional[int]): node bin size.

    Returns:
      tuple[bytes, dict[str, int]]: file data and offsets per node name.
    """
    offsets = {name: 0 for name, _ in nodes}
    # The second pass fills in the offsets that were determined by the first pass.
    for _ in range(2):
        file_offset = 40
        node_data = b""
        for name, function in nodes:
            if file_offset == bin_size:
                node_data += struct.pack("<I", bin_size)
                file_offset += 4

            data = function(offsets)
            offsets[name] = file_offset + 4
            node_data += struct.pack("<I", len(data) + 4) + data
            file_offset += len(data) + 4

    names = [name for name, _ in nodes]
    header = struct.pack(
        "<10I",
        names.index(system_class_node) if system_class_node else 0,
        names.index(root_namespace_node) if root_namespace_node else 0,
        *([0] * 7),
        bin_size,
    )
    # A cell with size 0 ends the file.
    if not nodes:
        return header, offsets

    return header + node_data + bytes(4), offsets


def _CreateNameNode(name):
    """Creates a name node.

    Args:
      name (str): name.

    Returns:
      bytes: node data.
    """
    data = f"{name:s}\x00".encode("utf-16-le")
    return data.ljust((len(data) + 3) & ~3, b"\x00") + _FOOTER


def _CreateNodeFunction(*values):
    """Creates a function that creates the data of a node.

    Args:
      values (tuple[int|str]): 32-bit values of the node, where a string is the name
          of a node that is replaced by the offset of that node.

    Returns:
      function: function that creates the node data from the offsets per node name.
    """
    return (
        lambda offsets: struct.pack(
            f"<{len(values):d}I", *(offsets.get(value, value) for value in values)
        )
        + _FOOTER
    )


def _CreateNodes(class_properties=(), instance_names=(None, None)):
    """Creates the nodes of a CIM repository.

    Args:
      class_properties (Optional[list[tuple]]): properties of the class.
      instance_names (Optional[tuple[str, str]]): names of the instances of the
          root and child namespaces.

    Returns:
      list[tuple[str, function]]: name and data function per node.
    """

    class_block = _CreateClassDefinitionBlock("TestClass", class_properties)
    nodes = [
        (
            "class_root",
            _CreateNodeFunction(
                0, "class_branch", 0, 9, "list", "class_tree", 0, "name_tree"
            ),
        ),
        (
            "namespace_root",
            _CreateNodeFunction(
                "namespace_tree", "name", "instance_branch", 0, 0, 0, "unknown5"
            ),
        ),
        ("class_branch", _CreateNodeFunction(0, "class_root", 0, "class_leaf", 0)),
        (
            "class_leaf",
            lambda _: _CreateBlock(class_block)
            + _CreateBlock(b"")
            + bytes((4 - len(class_block) % 4) % 4)
            + _FOOTER,
        ),
        ("list", _CreateNodeFunction(0, "list_element", 0, 0, 1)),
        ("list_element", _CreateNodeFunction(0, "name", "instance_branch", 0, 0, 0, 0)),
        (
            "instance_branch",
            _CreateNodeFunction(0, "class_root", 2, "instance_leaf", 0),
        ),
        (
            "instance_leaf",
            lambda _: _CreateBlock(
                _CreateInstanceBlock("TestClass", name=instance_names[0])
            )
            + _FOOTER,
        ),
        ("name", lambda _: _CreateNameNode("test")),
        ("class_tree", _CreateNodeFunction(1, 1, "sub_class_root")),
        ("name_tree", _CreateNodeFunction(1, 1, "name")),
        ("sub_class_root", _CreateNodeFunction(0, 0, 0, 0, 0, 0, 0, 0)),
        ("namespace_tree", _CreateNodeFunction(2, 1, "tree_branch")),
        ("tree_branch", _CreateNodeFunction(1, 10, 0, "tree_leaf")),
        ("tree_leaf", _CreateNodeFunction("leaf_value", 0, 0, 0, 0, 0, 0, 0, 0, 0)),
        ("leaf_value", _CreateNodeFunction("name", "child_root")),
        (
            "child_root",
            _CreateNodeFunction(0, 0, "child_instance_branch", 0, "list", 0, 0),
        ),
        (
            "child_instance_branch",
            _CreateNodeFunction(0, "class_root", 2, "child_instance_leaf", 0),
        ),
        (
            "child_instance_leaf",
            lambda _: _CreateBlock(
                _CreateInstanceBlock("TestClass", name=instance_names[1])
            )
            + _FOOTER,
        ),
        ("unknown5", lambda _: _CreateBlock(b"data") + _FOOTER),
    ]
    return nodes


class RepositoryFileTest(test_lib.BaseTestCase):
    """CIM repository (cim.rep) file tests."""

    # pylint: disable=protected-access

    def testReadNamespacesAndInstances(self):
        """Tests the ReadNamespaces and ReadInstances functions."""
        nodes = _CreateNodes(
            class_properties=_NAME_PROPERTY, instance_names=("ROOT", "CIMV2")
        )
        data, _ = _CreateRepositoryFile(nodes, "class_root", "namespace_root")

        test_file = wmi_repository.RepositoryFile()
        test_file._file_object = io.BytesIO(data)
        test_file.ReadFileObject(test_file._file_object)

        namespaces = list(test_file.ReadNamespaces())
        self.assertEqual(
            [instance.namespace for instance in namespaces], ["ROOT", "ROOT\\CIMV2"]
        )

        instances = list(test_file.ReadInstances())
        self.assertEqual(
            [instance.properties for instance in instances],
            [{"Name": "ROOT"}, {"Name": "CIMV2"}],
        )
        self.assertEqual(instances[0].class_name, "TestClass")

        class_instances = list(test_file.ReadClassDefinitions())
        self.assertEqual(
            [instance.properties for instance in class_instances], [{"Name": "ROOT"}]
        )

    def testReadNodesWithDebugOutput(self):
        """Tests the node read functions with debug output."""
        data, offsets = _CreateRepositoryFile(
            _CreateNodes(), "class_root", "namespace_root"
        )
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.RepositoryFile(
            debug=True, output_writer=output_writer
        )

        for method_name, name, description in (
            (
                "_ReadClassDefinitionRootNode",
                "class_root",
                "class definition root node",
            ),
            (
                "_ReadClassDefinitionBranchNode",
                "class_branch",
                "class definition branch node",
            ),
            (
                "_ReadClassDefinitionLeafNode",
                "class_leaf",
                "class definition leaf node",
            ),
            ("_ReadChildObjectsListNode", "list", "child objects list node"),
            (
                "_ReadChildObjectsListElementNode",
                "list_element",
                "child objects list element node",
            ),
            ("_ReadChildObjectsTreeRootNode", "class_tree", "child objects root node"),
            (
                "_ReadChildObjectsTreeBranchNode",
                "tree_branch",
                "child objects branch node",
            ),
            ("_ReadChildObjectsTreeLeafNode", "tree_leaf", "child objects leaf node"),
            ("_ReadInstanceRootNode", "namespace_root", "instance root node"),
            ("_ReadInstanceLeafNode", "instance_leaf", "instance leaf node"),
            ("_ReadInstanceLeafValueNode", "leaf_value", "instance leaf value node"),
            ("_ReadNameNode", "name", "name node"),
            ("_ReadUnknownNode5", "unknown5", "unknown node 5"),
        ):
            offset = offsets[name]
            size = struct.unpack("<I", data[offset - 4 : offset])[0]
            output_writer.output = []
            node = getattr(test_file, method_name)(
                data[offset : offset + size - 4], offset
            )

            self.assertIsNotNone(node)
            output = "".join(output_writer.output)
            self.assertIn(f"Reading {description:s} at offset: {offset:d} ", output)

    def testReadFileHeaderAndNodeBinHeaderWithDebugOutput(self):
        """Tests the header read functions with debug output."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.RepositoryFile(
            debug=True, output_writer=output_writer
        )

        file_header = test_file._ReadFileHeader(
            io.BytesIO(struct.pack("<10I", 1, 2, 3, 4, 5, 6, 7, 8, 9, 10))
        )
        node_bin_header = test_file._ReadNodeBinHeader(
            io.BytesIO(struct.pack("<I", 4096)), 0
        )

        self.assertEqual(file_header.node_bin_size, 10)
        self.assertEqual(node_bin_header.node_bin_size, 4096)
        self.assertIn("node bin header", "".join(output_writer.output))

    def testReadFileObjectWithNodeBin(self):
        """Tests the ReadFileObject function with a node bin header."""
        nodes = [
            ("first", lambda _: bytes(20)),
            ("second", lambda _: bytes(20)),
        ]
        # The second node bin starts after the first cell of 24 bytes.
        data, offsets = _CreateRepositoryFile(nodes, "first", "second", bin_size=64)

        test_file = wmi_repository.RepositoryFile()
        test_file.ReadFileObject(io.BytesIO(data))

        self.assertEqual(test_file._system_class_definition_root_node_offset, 44)
        self.assertEqual(test_file._root_namespace_node_offset, offsets["second"])
        self.assertEqual(offsets["second"], 72)

    def testReadFileObjectWithoutRootNamespace(self):
        """Tests the ReadFileObject function without a root namespace cell."""
        nodes = [("first", lambda _: bytes(20))]
        data, _ = _CreateRepositoryFile(nodes, "first", "first")
        # The root namespace cell number does not exist.
        data = data[:4] + struct.pack("<I", 5) + data[8:]

        test_file = wmi_repository.RepositoryFile()
        file_object = io.BytesIO(data)
        test_file.ReadFileObject(file_object)

        self.assertEqual(test_file._system_class_definition_root_node_offset, 44)
        self.assertIsNone(test_file._root_namespace_node_offset)
        self.assertEqual(file_object.tell(), len(data))

    def testReadInstanceWithMissingNodes(self):
        """Tests the _ReadInstance function with missing nodes."""

        nodes = [
            ("no_class", _CreateNodeFunction(0, 0, 2, 0, 0)),
            ("no_leaf", _CreateNodeFunction(0, 100, 2, 0, 0)),
            ("other_type", _CreateNodeFunction(0, 100, 1, 100, 0)),
            ("no_branch", _CreateNodeFunction(0, "empty_root", 2, 100, 0)),
            ("empty_root", _CreateNodeFunction(0, 0, 0, 0, 0, 0, 0, 0)),
            ("empty_class_branch", _CreateNodeFunction(0, 0, 0, 0, 0)),
        ]
        data, offsets = _CreateRepositoryFile(nodes, "no_class", "no_leaf")
        test_file = wmi_repository.RepositoryFile()
        file_object = io.BytesIO(data)

        for name in ("no_class", "no_leaf", "other_type", "no_branch"):
            self.assertIsNone(test_file._ReadInstance(file_object, offsets[name]))

        self.assertIsNone(
            test_file._ReadClassDefinition(file_object, offsets["empty_class_branch"])
        )

    def testReadWithoutRootNodes(self):
        """Tests the read functions without root nodes."""
        test_file = wmi_repository.RepositoryFile()
        test_file._root_namespace_node_offset = 0
        test_file._system_class_definition_root_node_offset = 0

        self.assertEqual(list(test_file.ReadClassDefinitions()), [])
        self.assertEqual(list(test_file.ReadInstances()), [])
        self.assertEqual(list(test_file.ReadNamespaces()), [])


class CIMObjectTest(test_lib.BaseTestCase):
    """CIM object tests."""

    # pylint: disable=protected-access

    def _CreateTestObject(self, test_class, *args):
        """Creates a CIM object with debug output.

        Args:
          test_class (type): class of the CIM object.
          args (tuple[object]): arguments to initialize the CIM object.

        Returns:
          tuple[object, TestOutputWriter]: CIM object and output writer.
        """
        output_writer = test_lib.TestOutputWriter()
        test_object = test_class(*args, debug=True, output_writer=output_writer)
        # Some classes do not pass these arguments on to their parent class.
        test_object._debug = True
        test_object._output_writer = output_writer
        return test_object, output_writer

    def testReadClassDefinitionBlockWithSuperClass(self):
        """Tests the ReadClassDefinitionBlock function with a super class."""
        test_class = wmi_repository.ClassDefinition()
        data = _CreateClassDefinitionBlock(
            "Child", properties=_NAME_PROPERTY, super_class_name="Parent"
        )

        test_class.ReadClassDefinitionBlock(data)

        self.assertEqual(test_class.name, "Child")
        self.assertEqual(test_class.super_class_name, "Parent")
        self.assertEqual(test_class.properties["Name"].qualifiers, {"type": "string"})
        self.assertFalse(test_class.IsAbstract())

    def testReadQualifiers(self):
        """Tests the _ReadQualifiers function."""
        test_class, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinition
        )
        values_data = _CreateCIMString("abstract") + _CreateCIMString("text")
        qualifiers_data = b"".join(
            [
                struct.pack("<IBIh", 0, 0, 0x0B, -1),
                struct.pack("<IBIi", 0x80000001, 0, 0x03, -5),
                struct.pack("<IBIf", 0x80000003, 0, 0x04, 1.5),
                struct.pack("<IBII", 0x80000063, 0, 0x08, 10),
                struct.pack("<IBII", 0x80000004, 0, 0x2008, 0),
            ]
        )
        qualifiers = test_class._ReadQualifiers(qualifiers_data, 0, values_data, 0)

        self.assertEqual(
            qualifiers,
            {
                "abstract": True,
                "key": -5,
                "read": 1.5,
                "unknown_99": "text",
                "write": None,
            },
        )
        test_class.qualifiers = qualifiers
        self.assertTrue(test_class.IsAbstract())
        self.assertRegex(
            "".join(output_writer.output), "Qualifier: 1 name index\t+: 1\n"
        )

    def testReadClassDefinitionPropertyName(self):
        """Tests the _ReadClassDefinitionPropertyName function."""
        test_class, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinition
        )

        name = test_class._ReadClassDefinitionPropertyName(0, 0x80000007, b"", 0)
        self.assertEqual(name, "dynamic")

        name = test_class._ReadClassDefinitionPropertyName(
            1, 0, _CreateCIMString("Name"), 0
        )
        self.assertEqual(name, "Name")

        output = "".join(output_writer.output)
        self.assertRegex(output, "Property: 0 name\t+: dynamic\n")
        self.assertRegex(output, "Property: 1 name string flags\t+: 0x00\n")

    def testReadClassDefinitionMethods(self):
        """Tests the _ReadClassDefinitionMethods function."""
        test_class, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinition
        )

        test_class._ReadClassDefinitionMethods(_CreateBlock(b"methods"))

        output = "".join(output_writer.output)
        self.assertRegex(output, "Methods block size\t+: 11 \\(0x0000000b\\)\n")
        self.assertIn("methods", output)

    def testReadClassDefinitionBlockWithDebugOutput(self):
        """Tests the ReadClassDefinitionBlock function with debug output."""
        test_class, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinition
        )

        # A class definition with properties cannot be debug printed.
        test_class.ReadClassDefinitionBlock(
            _CreateClassDefinitionBlock("Child", super_class_name="Parent")
        )

        output = "".join(output_writer.output)
        self.assertIn("Reading class definition block at offset: 0 ", output)
        self.assertRegex(output, "Super class name string\t+: Parent\n")
        self.assertIn("Reading class definition properties.", output)

    def testReadClassDefinitionProperties(self):
        """Tests the _ReadClassDefinitionProperties function."""
        test_class, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinition
        )
        values_data = _CreateCIMString("Name")
        definition_offset = len(values_data)
        values_data += struct.pack("<IHII", 8, 1, 0, 0) + _CreateBlock(b"")

        descriptor = test_class._GetDataTypeMap(
            "property_descriptor"
        ).CreateStructureValues(name_offset=0, definition_offset=definition_offset)
        properties = test_class._ReadClassDefinitionProperties(
            [descriptor], values_data, 0
        )

        self.assertEqual(list(properties), ["Name"])
        self.assertEqual(properties["Name"].value_data_type, 8)
        self.assertEqual(properties["Name"].index, 1)
        self.assertIn("Property: 0 definition:\n", "".join(output_writer.output))

    def testDebugPrintClassDefinition(self):
        """Tests the DebugPrint function of a class definition."""
        test_class, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinition
        )
        test_class.name = "Child"
        test_class.super_class_name = "Parent"
        test_class.qualifiers = {"abstract": True}

        test_class.DebugPrint()

        output = "".join(output_writer.output)
        for expected_string in (
            "Name\t+: Child\n",
            "Super class name\t+: Parent\n",
            "Qualifier: abstract\t+: True\n",
        ):
            self.assertRegex(output, expected_string)

    def testFormatValues(self):
        """Tests the value formatting functions."""
        test_class = wmi_repository.ClassDefinition()

        self.assertEqual(
            test_class._FormatIntegerAsDataType(8), "0x00000008 (CIM-TYPE-STRING)"
        )
        self.assertEqual(test_class._FormatIntegerAsDataType(1), "0x00000001 (UNKNOWN)")
        self.assertEqual(
            test_class._FormatIntegerAsPropertiesBlockSize(0x80000010),
            "16 (0x80000010)",
        )
        self.assertEqual(test_class._FormatArrayOfPropertyDescriptors([]), "")

    def testReadObjectRecords(self):
        """Tests the ReadObjectRecord functions with debug output."""
        test_reference, output_writer = self._CreateTestObject(
            wmi_repository.ClassDefinitionReference
        )
        super_class_name = "Parent".encode("utf-16-le")
        data = struct.pack("<I", 6) + super_class_name + struct.pack("<Q", 0)
        test_reference.ReadObjectRecord(data + _CreateBlock(b"block"))

        self.assertEqual(test_reference.super_class_name, "Parent")
        self.assertEqual(bytes(test_reference.data), b"block")
        self.assertRegex("".join(output_writer.output), "Super class name\t+: Parent\n")

        class_name_hash = "0" * 64
        data = class_name_hash.encode("utf-16-le") + bytes(16)
        test_reference, output_writer = self._CreateTestObject(
            wmi_repository.InstanceReference, "2.2"
        )
        test_reference.ReadObjectRecord(data + _CreateBlock(b"block"))

        self.assertEqual(test_reference.class_name_hash, class_name_hash)
        self.assertEqual(test_reference.offset, 144)
        self.assertIn("instance object record", "".join(output_writer.output))

        test_registration, output_writer = self._CreateTestObject(
            wmi_repository.Registration
        )
        data = b"".join(
            struct.pack("<I", len(string)) + string.encode("utf-16-le")
            for string in ("namespace", "class", "instance", "key")
        )
        test_registration.ReadObjectRecord(data + bytes(8))

        self.assertRegex(
            "".join(output_writer.output), "Instance name string\t+: instance\n"
        )

    def testReadInstanceBlockData(self):
        """Tests the ReadInstanceBlockData function with various property types."""
        properties = [
            ("flag", 0x0B, 0, "boolean"),
            ("number", 0x13, 2, "uint32"),
            ("text", 0x08, 6, "string"),
            ("unset", 0x08, 10, "string"),
            ("texts", 0x2008, 14, "string"),
            ("no_texts", 0x2008, 18, "string"),
            ("numbers", 0x2003, 22, "sint32"),
        ]
        class_value_data_map = wmi_repository.ClassValueDataMap()
        for name, data_type, offset, type_qualifier in properties:
            property_map = wmi_repository.PropertyValueDataMap(
                name, data_type, offset, 4
            )
            property_map.type_qualifier = type_qualifier
            class_value_data_map.properties[name] = property_map

        class_value_data_map.properties_size = 26

        values_data = _CreateCIMString("TestClass")
        text_offset = len(values_data)
        values_data += _CreateCIMString("value")
        array_offset = len(values_data)
        values_data += struct.pack("<II", 1, text_offset)

        property_values_data = b"".join(
            [
                b"\xff\xff",
                struct.pack("<I", 7),
                struct.pack("<I", text_offset),
                bytes(4),
                struct.pack("<I", array_offset),
                bytes(8),
            ]
        )
        instance_data = b"".join(
            [
                struct.pack("<IB2s", 0, 0, bytes(2)),
                property_values_data,
                _CreateBlock(b""),
                b"\x02" + struct.pack("<I", 1) + _CreateBlock(b"entry"),
                struct.pack("<I", 0),
                values_data,
            ]
        )
        test_instance = wmi_repository.Instance()

        test_instance.ReadInstanceBlockData(class_value_data_map, instance_data)

        self.assertEqual(test_instance.class_name, "TestClass")
        self.assertEqual(
            test_instance.properties,
            {
                "flag": True,
                "number": 7,
                "text": "value",
                "unset": None,
                "texts": ["value"],
                "no_texts": None,
                "numbers": None,
            },
        )
        test_instance, output_writer = self._CreateTestObject(wmi_repository.Instance)
        test_instance.class_name = "TestClass"
        test_instance.properties = {"number": 7}
        test_instance.namespace = "ROOT"
        test_instance.class_name_hash = "abc"
        test_instance.DebugPrint()

        output = "".join(output_writer.output)
        self.assertRegex(output, "Namespace\t+: ROOT\n")
        self.assertRegex(output, "Class name hash\t+: abc\n")
        self.assertRegex(output, "Property: number\t+: 7\n")

    def testReadQualifiersWithValuesWithoutSupport(self):
        """Tests the _ReadQualifiers function with types without value support."""

        class TestQualifierDescriptor:
            """Qualifier descriptor."""

            def __init__(self, name_index, value_data_type):
                """Initializes a qualifier descriptor.

                Args:
                  name_index (int): index of the predefined name.
                  value_data_type (int): value data type.
                """
                self.name_offset = 0x80000000 | name_index
                self.value_data_type = value_data_type

        class TestQualifierMap(data_format_test.ErrorDataTypeMap):
            """Data type map that also maps other value data types."""

            def MapByteStream(self, byte_stream, context=None, **unused_kwargs):
                """Maps the data type on a byte stream.

                Args:
                  byte_stream (bytes): byte stream.
                  context (Optional[dtfabric.DataTypeMapContext]): data type map
                      context.

                Returns:
                  TestQualifierDescriptor: qualifier descriptor.
                """
                context.byte_size = 2
                return TestQualifierDescriptor(byte_stream[0], byte_stream[1])

        class TestClassDefinition(wmi_repository.ClassDefinition):
            """Class definition that maps any qualifier value data type."""

            def _GetDataTypeMap(self, name):
                """Retrieves a data type map.

                Args:
                  name (str): name of the data type as defined by the format definition.

                Returns:
                  dtfabric.DataTypeMap: data type map.
                """
                return TestQualifierMap(None)

        # Date and time, reference and character types.
        qualifiers = TestClassDefinition()._ReadQualifiers(
            b"\x01\x65\x03\x66\x04\x67", 0, b"", 0
        )

        self.assertEqual(qualifiers, {"key": None, "read": None, "write": None})


class ClassValueDataMapTest(test_lib.BaseTestCase):
    """Class value data map tests."""

    def _CreateClass(self, name, properties):
        """Creates a class definition.

        Args:
          name (str): name of the class.
          properties (list[tuple[str, int, int, str]]): name, value data type, value
              data offset and type qualifier per property.

        Returns:
          ClassDefinition: class definition.
        """
        class_definition = wmi_repository.ClassDefinition()
        class_definition.ReadClassDefinitionBlock(
            _CreateClassDefinitionBlock(name, properties=properties)
        )
        return class_definition

    def testBuild(self):
        """Tests the Build function."""
        base_class = self._CreateClass("Base", [("One", 0x13, 0, "uint32:1")])
        parent_class = self._CreateClass("Parent", [("Two", 0x0B, 4, "Boolean")])
        class_definition = self._CreateClass("Child", [("Three", 0x08, 6, "string")])
        # A property without a type that overrides a property of a parent class.
        override = wmi_repository.ClassDefinitionProperty()
        override.name = "One"
        class_definition.properties["One"] = override

        class_value_data_map = wmi_repository.ClassValueDataMap()
        class_value_data_map.Build([base_class, parent_class, class_definition])

        self.assertEqual(class_value_data_map.class_name, "Child")
        self.assertEqual(class_value_data_map.derivation, ["Parent", "Base"])
        self.assertEqual(class_value_data_map.super_class_name, "Parent")
        self.assertEqual(class_value_data_map.dynasty, "Base")
        self.assertEqual(class_value_data_map.properties_size, 10)
        properties = class_value_data_map.properties
        self.assertEqual(
            [
                (name, value.offset, value.size, value.type_qualifier)
                for name, value in properties.items()
            ],
            [
                ("one", 0, 4, "uint32"),
                ("two", 4, 2, "boolean"),
                ("three", 6, 4, "string"),
            ],
        )

    def testBuildWithMissingTypeQualifier(self):
        """Tests the Build function with a missing type qualifier."""
        class_definition = self._CreateClass("Child", [])
        property_definition = wmi_repository.ClassDefinitionProperty()
        property_definition.name = "Name"
        class_definition.properties["Name"] = property_definition

        class_value_data_map = wmi_repository.ClassValueDataMap()
        with self.assertRaisesRegex(errors.ParseError, "Missing type qualifier"):
            class_value_data_map.Build([class_definition])


def _CreateMappingCopy(
    format_version, sequence_number, page_numbers, unknown_entries=(5, 0xFFFFFFFF)
):
    """Creates a copy of the mapping data of a mapping file.

    Args:
      format_version (int): format version.
      sequence_number (int): sequence number.
      page_numbers (list[int]): page number per mapped page number.
      unknown_entries (Optional[list[int]]): entries of the unknown table.

    Returns:
      bytes: mapping data.
    """
    if format_version == 1:
        data = struct.pack("<III", 0xABCD, sequence_number, 100)
        entries = b"".join(struct.pack("<I", number) for number in page_numbers)
    else:
        data = struct.pack("<IIIII", 0xABCD, sequence_number, 2, 1, 100)
        entries = b"".join(
            struct.pack("<6I", number, 0, 0, 0, 0, 0) for number in page_numbers
        )

    data += struct.pack("<I", len(page_numbers)) + entries
    data += struct.pack(
        f"<{len(unknown_entries) + 1:d}I", len(unknown_entries), *unknown_entries
    )
    return data + struct.pack("<I", 0xDCBA)


def _CreateIndexPage(keys=(), sub_pages=(), page_type=0xACCC, root_page_number=0):
    """Creates an index binary-tree page.

    Args:
      keys (Optional[list[list[str]]]): key segments per key.
      sub_pages (Optional[list[int]]): mapped page numbers of sub pages.
      page_type (Optional[int]): page type.
      root_page_number (Optional[int]): root page number.

    Returns:
      bytes: page data of 8192 bytes.
    """
    values = []
    key_offsets = []
    key_data = []
    for key in keys:
        key_offsets.append(len(key_data))
        key_data.append(len(key))
        for segment in key:
            key_data.append(len(values))
            values.append(segment)

    value_offsets = []
    value_data = b""
    for value in values:
        value_offsets.append(len(value_data))
        value_data += value.encode("ascii") + b"\x00"

    number_of_keys = len(keys)
    all_sub_pages = list(sub_pages) + [0] * (number_of_keys + 1 - len(sub_pages))

    body = b""
    if page_type == 0xACCC:
        body = b"".join(
            [
                struct.pack("<I", number_of_keys),
                bytes(4 * number_of_keys),
                struct.pack(f"<{number_of_keys + 1:d}I", *all_sub_pages),
                struct.pack(f"<{number_of_keys:d}H", *key_offsets),
                struct.pack(f"<{len(key_data) + 1:d}H", len(key_data), *key_data),
                struct.pack(f"<{len(values) + 1:d}H", len(values), *value_offsets),
                struct.pack("<H", len(value_data)),
                value_data,
            ]
        )

    header = struct.pack("<IIII", page_type, 0, 0, root_page_number)
    return (header + body).ljust(8192, b"\x00")


def _CreateObjectsPages(records):
    """Creates the objects data pages.

    Args:
      records (list[tuple[int, bytes]]): record identifier and data.

    Returns:
      bytes: objects data, where a record can continue in the next page.
    """
    data_offset = 16 * (len(records) + 1)
    descriptors = b""
    record_data = b""
    for identifier, data in records:
        descriptors += struct.pack(
            "<IIII", identifier, data_offset + len(record_data), len(data), 0
        )
        record_data += data

    return (descriptors + bytes(16) + record_data).ljust(8192, b"\x00")


def _Hash(string, format_version):
    """Determines the hash of a string as used in the index keys.

    Args:
      string (str): string.
      format_version (str): format version, "2.1" or "2.2".

    Returns:
      str: hexadecimal representation of the hash.
    """
    function = hashlib.md5 if format_version == "2.1" else hashlib.sha256
    return function(string.upper().encode("utf-16-le")).hexdigest()


def _CreateClassRecord(block):
    """Creates a class definition object record.

    Args:
      block (bytes): class definition block.

    Returns:
      bytes: object record data.
    """
    return struct.pack("<IQ", 0, 0) + _CreateBlock(block)


def _CreateInstanceRecord(format_version, class_name, name):
    """Creates an instance object record.

    Args:
      format_version (str): format version, "2.1" or "2.2".
      class_name (str): name of the class.
      name (str): value of the Name property or None if not set.

    Returns:
      bytes: object record data.
    """
    class_name_hash = _Hash(class_name, format_version).upper()
    return b"".join(
        [
            class_name_hash.encode("utf-16-le"),
            bytes(16),
            _CreateBlock(_CreateInstanceBlock(class_name, name=name)),
        ]
    )


class CIMRepositoryFileSetTest(test_lib.BaseTestCase):
    """CIM repository tests on a synthetic set of files."""

    # pylint: disable=protected-access

    def _CreateRepositoryFiles(self, format_version, properties=True):
        """Creates the data of the files of a CIM repository.

        Args:
          format_version (str): format version, "2.1" or "2.2".
          properties (Optional[bool]): True if the class has a Name property.

        Returns:
          tuple[bytes, bytes, dict[str, str]]: index and objects data and the keys
              per name.
        """
        class_name = "__NAMESPACE"
        class_hash = _Hash(class_name, format_version)
        class_block = _CreateClassDefinitionBlock(
            class_name, properties=_NAME_PROPERTY if properties else []
        )
        name = "CIMV2" if properties else None
        other_name = "Security" if properties else None
        records = [
            (1, _CreateClassRecord(class_block)),
            (2, _CreateInstanceRecord(format_version, class_name, name)),
            (3, _CreateInstanceRecord(format_version, class_name, other_name)),
        ]

        root_hash = _Hash("ROOT", format_version)
        wmi_hash = _Hash("ROOT\\WMI", format_version)
        keys = {}
        for key_name, data_type, name_hash, identifier, namespace in (
            ("class", "CD", class_hash, 1, "ROOT"),
            ("instance", "I", class_hash, 2, "ROOT"),
            ("child", "IL", class_hash, 3, "ROOT\\CIMV2"),
        ):
            data_size = len(records[identifier - 1][1])
            namespace_hash = _Hash(namespace, format_version)
            keys[key_name] = [
                f"NS_{namespace_hash:s}",
                f"CI_{name_hash:s}",
                f"{data_type:s}_{name_hash:s}.0.{identifier:d}.{data_size:d}",
            ]

        # A namespace of which the hash cannot be resolved and other keys.
        unresolved = [f"NS_{'0' * 32:s}", f"CI_{class_hash:s}", "R_0.0.0.0"]
        sub_page_keys = [
            keys["child"],
            unresolved,
            ["NS_1", "CI_other"],
            # A namespace without namespace instances.
            [f"NS_{root_hash:s}", "CI_other"],
            [f"NS_{wmi_hash:s}", "CI_other"],
            ["OTHER", "value"],
            keys["instance"],
        ]
        root_keys = [keys["class"], keys["instance"]]

        root_page_number = 1 if format_version == "2.1" else 0
        index_data = b"".join(
            [
                _CreateIndexPage(page_type=0xADDD, root_page_number=root_page_number),
                _CreateIndexPage(keys=root_keys, sub_pages=[2]),
                _CreateIndexPage(keys=sub_page_keys),
            ]
        )
        key_paths = {key_name: "\\".join([""] + key) for key_name, key in keys.items()}
        return index_data, _CreateObjectsPages(records), key_paths

    def _CreateMappingFile(self, format_version, sequence_number=1):
        """Creates mapping file data with an identity mapping.

        Args:
          format_version (str): format version, "2.1" or "2.2".
          sequence_number (Optional[int]): sequence number.

        Returns:
          bytes: file data.
        """
        version = 1 if format_version == "2.1" else 2
        copy = _CreateMappingCopy(version, sequence_number, [0, 1, 2])
        return copy + copy

    def _WriteFiles(self, path, files):
        """Writes files into a directory.

        Args:
          path (str): path of the directory.
          files (dict[str, bytes]): file data per filename.
        """
        for filename, data in files.items():
            with open(os.path.join(path, filename), "wb") as file_object:
                file_object.write(data)

    def _CheckRepository(self, test_repository, format_version, keys):
        """Checks the values of a synthetic repository.

        Args:
          test_repository (CIMRepository): CIM repository.
          format_version (str): expected format version.
          keys (dict[str, str]): keys per name.
        """
        self.assertEqual(test_repository.format_version, format_version)

        index_keys = list(test_repository.GetIndexKeys())
        self.assertEqual(len(index_keys), 9)
        self.assertEqual(index_keys[0], keys["class"])

        instances = list(test_repository.GetInstances())
        self.assertEqual(
            [instance.properties["Name"] for instance in instances],
            ["CIMV2", "Security", "CIMV2"],
        )
        self.assertEqual(instances[0].class_name, "__NAMESPACE")

        namespaces = list(test_repository.GetNamespaces())
        self.assertEqual(
            sorted(instance.namespace for instance in namespaces),
            ["ROOT\\CIMV2", "ROOT\\CIMV2\\Security"],
        )
        self.assertEqual(len(list(test_repository.GetNamespaces())), 2)

        object_record = test_repository.GetObjectRecordByKey(keys["instance"])
        self.assertEqual(object_record.data_type, "I")

    def testOpenWithIndexAndObjectsMapFiles(self):
        """Tests the Open function with index.map and objects.map files."""
        for format_version in ("2.1", "2.2"):
            index_data, objects_data, keys = self._CreateRepositoryFiles(format_version)
            mapping_data = self._CreateMappingFile(format_version)
            test_repository = wmi_repository.CIMRepository(
                file_system_helper=test_lib.TestFileSystemHelper()
            )

            with tempfile.TemporaryDirectory(
                ignore_cleanup_errors=True
            ) as temp_directory:
                self._WriteFiles(
                    temp_directory,
                    {
                        "INDEX.BTR": index_data,
                        "INDEX.MAP": mapping_data,
                        "OBJECTS.DATA": objects_data,
                        "OBJECTS.MAP": mapping_data,
                    },
                )
                test_repository.Open(temp_directory)
                try:
                    self._CheckRepository(test_repository, format_version, keys)
                finally:
                    test_repository.Close()

            self.assertEqual(list(test_repository.GetIndexKeys()), [])

    def testOpenWithActiveMappingFile(self):
        """Tests the Open function with mapping[1-3].map files."""
        index_data, objects_data, _ = self._CreateRepositoryFiles("2.2")
        test_repository = wmi_repository.CIMRepository(
            file_system_helper=test_lib.TestFileSystemHelper()
        )

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            self._WriteFiles(
                temp_directory,
                {
                    "INDEX.BTR": index_data,
                    "MAPPING1.MAP": self._CreateMappingFile("2.2", 1),
                    "MAPPING2.MAP": self._CreateMappingFile("2.2", 3),
                    "MAPPING3.MAP": self._CreateMappingFile("2.2", 2),
                    "MAPPING.VER": struct.pack("<I", 1),
                    "OBJECTS.DATA": objects_data,
                },
            )
            with self.assertLogs(level="WARNING") as logs:
                test_repository.Open(temp_directory)

            try:
                instances = list(test_repository.GetInstances())
            finally:
                test_repository.Close()

        self.assertIn("Mismatch in active mapping file number", logs.output[0])
        self.assertEqual(len(instances), 3)

    def testOpenWithSingleFiles(self):
        """Tests the Open function with the path of a single file."""
        index_data, _, _ = self._CreateRepositoryFiles("2.1")
        cim_rep_data, _ = _CreateRepositoryFile(
            _CreateNodes(
                class_properties=_NAME_PROPERTY, instance_names=("ROOT", "CIMV2")
            ),
            "class_root",
            "namespace_root",
        )

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            self._WriteFiles(
                temp_directory,
                {
                    "cim.rep": cim_rep_data,
                    "index.btr": index_data,
                    "index.map": self._CreateMappingFile("2.1"),
                },
            )
            test_repository = wmi_repository.CIMRepository(
                file_system_helper=test_lib.TestFileSystemHelper()
            )
            test_repository.Open(os.path.join(temp_directory, "index.map"))
            self.assertIsNone(test_repository.format_version)

            test_repository.Open(os.path.join(temp_directory, "index.btr"))
            self.assertEqual(test_repository.format_version, "2.1")
            self.assertEqual(len(list(test_repository.GetIndexKeys())), 9)
            test_repository.Close()

            test_repository = wmi_repository.CIMRepository(
                file_system_helper=test_lib.TestFileSystemHelper()
            )
            test_repository.Open(os.path.join(temp_directory, "cim.rep"))
            namespaces = list(test_repository.GetNamespaces())
            instances = list(test_repository.GetInstances())
            test_repository._repository_file.Close()

        self.assertEqual(test_repository.format_version, "2.0")
        self.assertEqual(len(namespaces), 2)
        self.assertEqual(len(instances), 2)

    def testOpenFilesWithDebugOutput(self):
        """Tests the open file functions with debug output."""
        output_writer = test_lib.TestOutputWriter()
        test_repository = wmi_repository.CIMRepository(
            debug=True,
            file_system_helper=test_lib.TestFileSystemHelper(),
            output_writer=output_writer,
        )
        # Debug printing fails on unknown table entries and index page bodies.
        copy = _CreateMappingCopy(2, 1, [0], unknown_entries=[])
        cim_rep_data, _ = _CreateRepositoryFile([], None, None)

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            self._WriteFiles(
                temp_directory,
                {
                    "cim.rep": cim_rep_data,
                    "index.btr": _CreateIndexPage(page_type=0xBADD),
                    "index.map": copy + copy,
                    "mapping.ver": struct.pack("<I", 1),
                    "mapping1.map": copy + copy,
                    "objects.data": bytes(8192),
                },
            )
            for test_file in (
                test_repository._OpenMappingFile(temp_directory, "index.map"),
                test_repository._GetActiveMappingFile(temp_directory),
                test_repository._OpenIndexBinaryTreeFile(temp_directory),
                test_repository._OpenObjectsDataFile(temp_directory),
                test_repository._OpenRepositoryFile(temp_directory),
            ):
                self.assertIsNotNone(test_file)
                test_file.Close()

        output = "".join(output_writer.output)
        self.assertIn("Mapping.ver file number: 1\n", output)
        self.assertIn("Active mapping file: mapping1.map\n", output)
        for filename in ("index.map", "index.btr", "objects.data", "cim.rep"):
            self.assertIn(filename, output)

    def testOpenWithoutObjectsMapFile(self):
        """Tests the Open function with index.map but without objects.map."""
        index_data, objects_data, keys = self._CreateRepositoryFiles("2.2")
        mapping_data = self._CreateMappingFile("2.2")
        test_repository = wmi_repository.CIMRepository(
            file_system_helper=test_lib.TestFileSystemHelper()
        )

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            self._WriteFiles(
                temp_directory,
                {
                    "INDEX.BTR": index_data,
                    "INDEX.MAP": mapping_data,
                    "MAPPING1.MAP": mapping_data,
                    "OBJECTS.DATA": objects_data,
                },
            )
            test_repository.Open(temp_directory)
            try:
                self._CheckRepository(test_repository, "2.2", keys)
            finally:
                test_repository.Close()

    def testReadClassDefinitionsWithDebugOutput(self):
        """Tests reading class definitions from object records with debug output."""
        index_data, objects_data, _ = self._CreateRepositoryFiles(
            "2.2", properties=False
        )
        output_writer = test_lib.TestOutputWriter()
        test_repository = wmi_repository.CIMRepository(
            debug=True, output_writer=output_writer
        )
        test_repository.format_version = "2.2"

        # The index file has no debug output, since that fails on page bodies.
        index_file = wmi_repository.IndexBinaryTreeFile()
        index_file._file_object = io.BytesIO(index_data)
        index_file._file_size = len(index_data)
        objects_file = wmi_repository.ObjectsDataFile()
        objects_file.ReadFileObject(io.BytesIO(objects_data))
        objects_file._file_size = len(objects_data)
        mapping_table = wmi_repository.MappingFile()._GetDataTypeMap(
            "cim_map_mapping_table_v1"
        )
        table = mapping_table.MapByteStream(struct.pack("<IIII", 3, 0, 1, 2))

        test_repository._index_binary_tree_file = index_file
        test_repository._index_mapping_table = wmi_repository.MappingTable(table)
        test_repository._objects_data_file = objects_file
        test_repository._objects_mapping_table = wmi_repository.MappingTable(table)

        test_repository._ReadClassDefinitionsFromObjectRecords()
        class_value_data_map = test_repository._GetClassValueMapByHash(
            _Hash("__NAMESPACE", "2.2")
        )

        self.assertEqual(class_value_data_map.class_name, "__NAMESPACE")
        output = "".join(output_writer.output)
        self.assertIn("Class definitions:\n", output)
        self.assertEqual(output.count("Class definition:\n"), 2)

    def testOpenMissingFiles(self):
        """Tests the open file functions with missing files."""
        test_repository = wmi_repository.CIMRepository(
            file_system_helper=test_lib.TestFileSystemHelper()
        )
        with tempfile.TemporaryDirectory() as temp_directory:
            for function in (
                test_repository._OpenIndexBinaryTreeFile,
                test_repository._OpenMappingVersionFile,
                test_repository._OpenObjectsDataFile,
                test_repository._OpenRepositoryFile,
                test_repository._GetActiveMappingFile,
            ):
                self.assertIsNone(function(temp_directory))

            self.assertIsNone(
                test_repository._OpenMappingFile(temp_directory, "index.map")
            )

    def testReadInstanceWithClassName(self):
        """Tests the _ReadInstance function with a class name."""
        test_repository = wmi_repository.CIMRepository()
        test_repository.format_version = "2.1"
        class_definition = wmi_repository.ClassDefinition()
        class_definition.ReadClassDefinitionBlock(
            _CreateClassDefinitionBlock("Child", super_class_name="Parent")
        )
        parent_class_definition = wmi_repository.ClassDefinition()
        parent_class_definition.ReadClassDefinitionBlock(
            _CreateClassDefinitionBlock("Parent", properties=_NAME_PROPERTY)
        )
        test_repository._class_definitions_by_hash = {
            _Hash("Child", "2.1"): class_definition,
            _Hash("Parent", "2.1"): parent_class_definition,
        }
        instance_reference = wmi_repository.InstanceReference("2.1")
        instance_reference.class_name = "Child"
        instance_reference.data = _CreateInstanceBlock("Child", name="value")
        instance_reference.offset = 0

        instance = test_repository._ReadInstance(instance_reference)

        self.assertEqual(instance.properties, {"Name": "value"})
        self.assertEqual(instance.derivation, ["Parent"])

        with self.assertRaisesRegex(RuntimeError, "class with hash: 00"):
            test_repository._GetClassValueMapByHash("00")

    def testGetKeyValuesWithUnsupportedValues(self):
        """Tests the _GetObjectRecordValuesFromKey function with unsupported keys."""
        test_repository = wmi_repository.CIMRepository()
        expected_values = (None, None, None, None, None)

        self.assertEqual(
            test_repository._GetObjectRecordValuesFromKey("NS_1"), expected_values
        )
        for key_segment, warning in (
            ("CD_a.1", "number of key values"),
            ("CD_a.x.2.3", "page number"),
            ("CD_a.1.x.3", "record identifier"),
            ("CD_a.1.2.x", "data size"),
        ):
            with self.assertLogs(level="WARNING") as logs:
                values = test_repository._GetObjectRecordValuesFromKey(key_segment)

            self.assertEqual(values, expected_values)
            self.assertIn(warning, logs.output[0])

    def testGetPagesWithInvalidData(self):
        """Tests the page retrieval functions with missing and unsupported pages."""
        test_repository = wmi_repository.CIMRepository()

        with self.assertRaisesRegex(RuntimeError, "not opened"):
            test_repository._GetObjectRecord("I", 0, 1, 1)

        index_file = wmi_repository.IndexBinaryTreeFile()
        index_file._file_object = io.BytesIO(_CreateIndexPage())
        index_file._file_size = 8192
        test_repository._index_binary_tree_file = index_file

        mapping_table = wmi_repository.MappingFile()._GetDataTypeMap(
            "cim_map_mapping_table_v1"
        )
        table = mapping_table.MapByteStream(struct.pack("<III", 2, 0, 5))
        test_repository._index_mapping_table = wmi_repository.MappingTable(table)
        test_repository._objects_mapping_table = wmi_repository.MappingTable(table)

        with self.assertLogs(level="WARNING") as logs:
            self.assertIsNone(test_repository._GetIndexPageByMappedPageNumber(1))

        self.assertIn("index binary-tree page: 5", logs.output[0])

        with self.assertRaisesRegex(RuntimeError, "page type: 0xaccc"):
            test_repository._GetIndexFirstMappedPage()

        test_repository.format_version = "2.2"
        with self.assertLogs(level="WARNING") as logs:
            self.assertIsNone(test_repository._GetIndexRootPage())

        self.assertIn("root page: 5", logs.output[0])

        index_file._file_size = 0
        with self.assertRaisesRegex(RuntimeError, "first mapped"):
            test_repository._GetIndexFirstMappedPage()

        objects_file = wmi_repository.ObjectsDataFile()
        objects_file.ReadFileObject(io.BytesIO(_CreateObjectsPages([(1, b"ab")])))
        objects_file._file_size = 8192
        test_repository._objects_data_file = objects_file

        with self.assertLogs(level="WARNING"):
            with self.assertRaisesRegex(errors.ParseError, "data segment: 0"):
                test_repository._GetObjectRecord("I", 1, 1, 2)

        # The descriptor refers to data beyond the end of the file.
        data = struct.pack("<IIII", 1, 8192, 2, 0) + bytes(16)
        objects_file.ReadFileObject(io.BytesIO(data))
        with self.assertRaisesRegex(errors.ParseError, "data segment: 0"):
            test_repository._GetObjectRecord("I", 0, 1, 2)


class ObjectsDataPageTest(test_lib.BaseTestCase):
    """Objects data page tests."""

    # pylint: disable=protected-access

    def testGetObjectDescriptor(self):
        """Tests the GetObjectDescriptor function."""
        test_file = wmi_repository.ObjectsDataFile()
        objects_page = wmi_repository.ObjectsDataPage(0)
        data = _CreateObjectsPages([(1, b"ab")])
        test_file._ReadObjectDescriptors(io.BytesIO(data), objects_page)

        object_descriptor = objects_page.GetObjectDescriptor(1, 2)
        self.assertEqual(object_descriptor.data_offset, 32)

        for identifier, data_size, warning in (
            (2, 2, "not found"),
            (1, 3, "size mismatch"),
        ):
            with self.assertLogs(level="WARNING") as logs:
                self.assertIsNone(
                    objects_page.GetObjectDescriptor(identifier, data_size)
                )

            self.assertIn(warning, logs.output[0])

    def testReadObjectDescriptorWithDebugOutput(self):
        """Tests the _ReadObjectDescriptor function with debug output."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.ObjectsDataFile(
            debug=True, output_writer=output_writer
        )

        file_object = io.BytesIO(_CreateObjectsPages([(7, b"ab")]))
        object_descriptor = test_file._ReadObjectDescriptor(file_object)

        self.assertEqual(object_descriptor.identifier, 7)
        self.assertEqual(object_descriptor.data_file_offset, 32)
        output = "".join(output_writer.output)
        self.assertIn("Reading object descriptor at offset: 0 ", output)
        self.assertIn("Object descriptor data", output)

    def testReadObjectRecordDataSegment(self):
        """Tests the ReadObjectRecordDataSegment function with debug output."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.ObjectsDataFile(
            debug=True, output_writer=output_writer
        )
        test_file.ReadFileObject(io.BytesIO(bytes(8190) + b"abcdef"))
        objects_page = test_file._ReadPage(test_file._file_object, 0, True)

        data = test_file.ReadObjectRecordDataSegment(objects_page, 8190, 6)

        # The segment does not continue past the end of the page.
        self.assertEqual(data, b"ab")
        self.assertIn("segment at offset: 8190", "".join(output_writer.output))


class IndexBinaryTreeAndMappingFileDebugTest(test_lib.BaseTestCase):
    """Index binary-tree and mapping file debug output tests."""

    # pylint: disable=protected-access

    def testReadIndexBinaryTreeFile(self):
        """Tests reading index binary-tree pages."""
        data = _CreateIndexPage(
            keys=[["NS_1", "CD_2"]], sub_pages=[3, 0xFFFFFFFF]
        ) + _CreateIndexPage(page_type=0xBADD)

        test_file = wmi_repository.IndexBinaryTreeFile()
        index_page = test_file._ReadPage(io.BytesIO(data), 0)

        self.assertEqual(index_page.keys, ["\\NS_1\\CD_2"])
        self.assertEqual(index_page.sub_pages, [3])
        self.assertEqual(index_page.number_of_keys, 1)

        # A deleted page has no body, which is debug printed without errors.
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.IndexBinaryTreeFile(
            debug=True, output_writer=output_writer
        )
        test_file._file_size = 8192
        test_file.ReadFileObject(io.BytesIO(data[8192:]))

        output = "".join(output_writer.output)
        self.assertIn("0xbadd (Is deleted)", output)
        self.assertIn("Trailing data", output)

    def testReadPageValueDataWithInvalidString(self):
        """Tests the _ReadPageValueData function with a mapping error."""

        class TestIndexBinaryTreeFile(wmi_repository.IndexBinaryTreeFile):
            """Index binary-tree file with a string that cannot be mapped."""

            _STRING = data_format_test.ErrorDataTypeMap(None)

        test_file = TestIndexBinaryTreeFile()

        with self.assertRaisesRegex(errors.ParseError, "page value: 0"):
            test_file._ReadPage(io.BytesIO(_CreateIndexPage(keys=[["a"]])), 0)

    def testFormatPageNumbers(self):
        """Tests the _FormatIntegerAsPageNumber functions."""
        for test_file in (
            wmi_repository.IndexBinaryTreeFile(),
            wmi_repository.MappingFile(),
        ):
            self.assertEqual(test_file._FormatIntegerAsPageNumber(5), "5")
            self.assertEqual(
                test_file._FormatIntegerAsPageNumber(0xFFFFFFFF),
                "0xffffffff (unavailable)",
            )

    def testReadMappingFile(self):
        """Tests reading a mapping file with debug output."""
        copy = _CreateMappingCopy(2, 9, [7, 8], unknown_entries=[])
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.MappingFile(debug=True, output_writer=output_writer)
        test_file._file_size = len(copy) * 2
        test_file.ReadFileObject(io.BytesIO(copy + copy))

        self.assertEqual(test_file.format_version, 2)
        self.assertEqual(test_file.sequence_number, 9)
        mapping_table = test_file.GetIndexMappingTable()
        self.assertEqual(mapping_table.ResolveMappedPageNumber(0), 7)

        output = "".join(output_writer.output)
        self.assertIn("Mapping table:\n", output)
        self.assertIn("  Entry: 1:\n", output)
        self.assertIn("Unknown table:\n", output)

        test_file._file_size = len(copy)
        with self.assertRaisesRegex(errors.ParseError, "second file header"):
            test_file.ReadFileObject(io.BytesIO(copy))

    def testReadPageValueDataWithDebugOutput(self):
        """Tests the _ReadPageValueData function with debug output."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.IndexBinaryTreeFile(
            debug=True, output_writer=output_writer
        )
        index_page = wmi_repository.IndexBinaryTreePage()
        index_page.page_value_offsets = [0, 2]
        page_body = test_file._GetDataTypeMap("cim_page_body").CreateStructureValues(
            value_data=b"a\x00b\x00"
        )

        test_file._ReadPageValueData(index_page, page_body)

        self.assertEqual(index_page.page_values, ["a", "b"])
        self.assertRegex("".join(output_writer.output), "Page value: 1 data\t+: b\n")

    def testDebugPrintPageBodyWithoutEntries(self):
        """Tests the _DebugPrintPageBody function on a body without entries."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wmi_repository.IndexBinaryTreeFile(
            debug=True, output_writer=output_writer
        )
        # Printing sub page numbers and offsets fails, so the lists are empty.
        page_body = test_file._GetDataTypeMap("cim_page_body").CreateStructureValues(
            key_data=b"\x01\x00",
            key_data_size=1,
            key_offsets=[],
            number_of_keys=0,
            number_of_values=0,
            sub_pages=[],
            unknown2=[9],
            value_data=b"abc",
            value_data_size=3,
            value_offsets=[],
        )

        test_file._DebugPrintPageBody(page_body)

        output = "".join(output_writer.output)
        self.assertRegex(output, "Unknown2: 0\t+: 9\n")
        self.assertRegex(output, "Key data size\t+: 1 \\(2 bytes\\)\n")
        self.assertRegex(output, "Value data size\t+: 3 \\(6 bytes\\)\n")

    def testReadPageWithDebugOutput(self):
        """Tests that the _ReadPage function debug prints the page body."""

        class TestIndexBinaryTreeFile(wmi_repository.IndexBinaryTreeFile):
            """Index binary-tree file that records the page body functions."""

            def __init__(self, output_writer):
                """Initializes an index binary-tree file for testing.

                Args:
                  output_writer (OutputWriter): output writer.
                """
                super().__init__(debug=True, output_writer=output_writer)
                self.page_bodies = []

            def _DebugPrintPageBody(self, page_body):
                """Records a page body.

                Args:
                  page_body (cim_page_body): page body.
                """
                self.page_bodies.append(page_body)

            def _ReadPageKeyData(self, index_binary_tree_page, page_body):
                """Reads no page key data.

                Args:
                  index_binary_tree_page (IndexBinaryTreePage): index binary-tree page.
                  page_body (cim_page_body): page body.
                """

        output_writer = test_lib.TestOutputWriter()
        test_file = TestIndexBinaryTreeFile(output_writer)

        index_page = test_file._ReadPage(io.BytesIO(_CreateIndexPage(keys=[["a"]])), 0)

        self.assertEqual(index_page.page_values, ["a"])
        self.assertEqual(len(test_file.page_bodies), 1)
        self.assertEqual(test_file.page_bodies[0].number_of_keys, 1)
        self.assertIn("Page body data", "".join(output_writer.output))


class RepositoryFileHierarchyDebugTest(test_lib.BaseTestCase):
    """CIM repository (cim.rep) hierarchy tests with debug output."""

    # pylint: disable=protected-access

    class _TestRepositoryFile(wmi_repository.RepositoryFile):
        """Repository file with node cells and instances read without output.

        Debug printing of node cells and instances fails, so these are replaced to
        test the debug output of the functions that read the hierarchies.

        Attributes:
          instance_offsets (list[int]): offsets of the instances that were read.
        """

        def __init__(self, output_writer):
            """Initializes a repository file for testing.

            Args:
              output_writer (OutputWriter): output writer.
            """
            super().__init__(debug=True, output_writer=output_writer)
            self.instance_offsets = []

        def _ReadInstance(self, file_object, branch_node_offset):
            """Records the offset of an instance.

            Args:
              file_object (file): file-like object.
              branch_node_offset (int): offset of the instance branch node.

            Returns:
              int: offset of the instance branch node.
            """
            self.instance_offsets.append(branch_node_offset)
            return branch_node_offset

        def _ReadNodeCell(self, file_object, file_offset, cell_number=None):
            """Reads a node cell without debug output.

            Args:
              file_object (file): file-like object.
              file_offset (int): offset of the node cell.
              cell_number (Optional[int]): number of the node cell.

            Returns:
              cim_rep_node_cell: node cell.
            """
            quiet_file = wmi_repository.RepositoryFile()
            return quiet_file._ReadNodeCell(file_object, file_offset)

    def _CreateTestData(self):
        """Creates repository file data.

        Returns:
          tuple[bytes, dict[str, int]]: file data and offsets per node name.
        """
        nodes = _CreateNodes()
        # The debug code also reads the child instance root node, which has a list
        # of child objects, as a class definition root node that is 4 bytes larger.
        index = [name for name, _ in nodes].index("child_root")
        function = nodes[index][1]
        nodes[index] = ("child_root", lambda offsets: function(offsets) + bytes(4))

        return _CreateRepositoryFile(nodes, "class_root", "namespace_root")

    def testReadClassDefinitionHierarchy(self):
        """Tests the _ReadClassDefinitionHierarchy function."""
        data, offsets = self._CreateTestData()
        output_writer = test_lib.TestOutputWriter()
        test_file = self._TestRepositoryFile(output_writer)

        instances = list(
            test_file._ReadClassDefinitionHierarchy(
                io.BytesIO(data), offsets["class_root"]
            )
        )

        self.assertEqual(instances, [offsets["instance_branch"]])

        output = "".join(output_writer.output)
        self.assertRegex(output, "Class definition:\n    Name\t+: TestClass\n")
        self.assertIn("Reading list element: 1\n", output)
        self.assertIn(f"Reading name node at offset: {offsets['name']:d} ", output)

    def testReadInstanceHierarchy(self):
        """Tests the _ReadInstanceHierarchy function."""
        data, offsets = self._CreateTestData()
        output_writer = test_lib.TestOutputWriter()
        test_file = self._TestRepositoryFile(output_writer)

        instances = list(
            test_file._ReadInstanceHierarchy(
                io.BytesIO(data), offsets["namespace_root"]
            )
        )

        self.assertEqual(
            instances,
            [offsets["instance_branch"], offsets["child_instance_branch"]],
        )
        self.assertEqual(test_file.instance_offsets, instances)

        output = "".join(output_writer.output)
        self.assertIn(
            f"Reading unknown node 5 at offset: {offsets['unknown5']:d} ", output
        )
        self.assertEqual(output.count("Reading name node at offset"), 3)
        self.assertIn("Reading list element: 1\n", output)
        self.assertIn("Reading class definition root node", output)

    def testReadInstanceBranchNode(self):
        """Tests the _ReadInstanceBranchNode function."""

        class TestRepositoryFile(wmi_repository.RepositoryFile):
            """Repository file that records the structures that are printed."""

            def __init__(self, output_writer):
                """Initializes a repository file for testing.

                Args:
                  output_writer (OutputWriter): output writer.
                """
                super().__init__(debug=True, output_writer=output_writer)
                self.printed_structures = []

            def _DebugPrintStructureObject(self, structure_object, debug_info):
                """Records a structure object.

                Args:
                  structure_object (object): structure object.
                  debug_info (list[tuple[str, str, str]]): debug information.
                """
                self.printed_structures.append(structure_object)

        output_writer = test_lib.TestOutputWriter()
        test_file = TestRepositoryFile(output_writer)
        data = struct.pack("<5I", 1, 2, 3, 4, 5) + bytes(12)

        branch_node = test_file._ReadInstanceBranchNode(data, 44)

        self.assertEqual(branch_node.instance_leaf_node_offset, 4)
        self.assertEqual(test_file.printed_structures, [branch_node])
        self.assertIn(
            "Reading instance branch node at offset: 44 ",
            "".join(output_writer.output),
        )


if __name__ == "__main__":
    unittest.main()
