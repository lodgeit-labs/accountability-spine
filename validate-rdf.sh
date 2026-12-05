#!/usr/bin/env sh
set -eu
PYSHACL="pyshacl"
SHAPES="./rdf/shapes/accountability-spine.shacl.ttl"
ONTOLOGY="./rdf/ontology/accountability-spine.ttl"

echo "=== Passing example ==="
$PYSHACL -s "$SHAPES" -e "$ONTOLOGY" -f human ./rdf/examples/passing-report.ttl
pass_code=$?

echo
echo "=== Failing unresolved exception example ==="
set +e
$PYSHACL -s "$SHAPES" -e "$ONTOLOGY" -f human ./rdf/examples/failing-unresolved-exception.ttl
fail_code=$?
set -e

echo
echo "PASS_EXIT=$pass_code"
echo "FAIL_EXIT=$fail_code"
echo "Expected: PASS_EXIT=0 and FAIL_EXIT=1 because the failing fixture must not conform."
[ "$pass_code" -eq 0 ]
[ "$fail_code" -eq 1 ]
