#!/usr/bin/env python3
"""Compare native text_from_nbt with the checksum-pinned 26.3 client codec.

Run after preparing the pinned game artifacts with tools/lab.py.
"""
import os
from pathlib import Path
import subprocess
import tempfile

import lab
import oracle_harness
import test_model_baking_parity as baking
import test_rust_parity as base

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    "{text:'x',click_event:{action:'custom',id:'test:action',payload:{byte:1b,long:3L,bytes:[B;1b,2b]}}}",
    "{text:'x',click_event:{action:'show_dialog',dialog:{type:'minecraft:notice',title:'Hello',can_close_with_escape:0b}}}",
    "{text:'x',hover_event:{action:'show_item',id:'minecraft:stone',components:{'minecraft:custom_data':{byte:1b,long:3L,bytes:[B;1b,2b]}}}}",
    "{text:'plain'}", "{text:1}", "{unknown:'x'}", "{text:'x',bold:1b}",
    "{text:'x',bold:0b}", "{text:'x',color:'gold'}", "{text:'x',color:'not-a-color'}",
    "{text:'x',click_event:{action:'change_page',page:2}}",
    "{text:'x',click_event:{action:'change_page',page:2b}}",
    "{text:'x',click_event:{action:'change_page',page:2s}}",
    "{text:'x',click_event:{action:'change_page',page:2L}}",
    "{text:'x',click_event:{action:'change_page',page:4294967298L}}",
    "{text:'x',click_event:{action:'change_page',page:-4294967294L}}",
    "{text:'x',click_event:{action:'change_page',page:4294967296L}}",
    "{text:'x',click_event:{action:'change_page',page:2.0d}}",
    "{text:'x',click_event:{action:'change_page',page:2.0f}}",
    "{text:'x',click_event:{action:'change_page',page:2.5d}}",
    "{text:'x',click_event:{action:'change_page',page:2147483647.5d}}",
    "{text:'x',click_event:{action:'change_page',page:2.9f}}",
    "{text:'x',click_event:{action:'change_page',page:2147483648.0d}}",
    "{text:'x',click_event:{action:'change_page',page:3.0e9f}}",
    "{text:'x',click_event:{action:'change_page',page:0.5d}}",
    "{text:'x',click_event:{action:'change_page',page:-1.5d}}",
    "{text:'x',click_event:{action:'change_page',page:0}}",
    "{text:'x',click_event:{action:'change_page',page:'two'}}",
    "{text:'x',extra:[{text:'child',click_event:{action:'change_page',page:2.0d}}]}",
    "{text:'x',hover_event:{action:'show_text',value:{text:'child',click_event:{action:'change_page',page:2}}}}",
    "{text:'x',hover_event:{action:'show_text',value:{text:1}}}",
    "{text:'x',extra:[{text:'child',click_event:{action:'change_page',page:0}}]}",
]


def main():
    lock, jars, _ = base.verify_artifacts()
    libraries = baking.client_libraries()
    with tempfile.TemporaryDirectory(prefix='horizon-text-nbt-') as tmp:
        tmp = Path(tmp)
        cases, output = tmp / 'cases.txt', tmp / 'vanilla.txt'
        cases.write_text('\n'.join(CASES) + '\n', encoding='utf-8')
        classes, dependencies, _ = oracle_harness.compile_oracle(
            tmp, 'VanillaNativeTextNbtOracle', jars, libraries, lock['minecraft']['java_major'])
        oracle_harness.java_run(tmp, classes, dependencies, 'VanillaNativeTextNbtOracle',
                                [cases, output], 'vanilla')
        env = dict(os.environ, HORIZON_TEXT_NBT_CASES=str(cases), HORIZON_TEXT_NBT_ORACLE=str(output))
        subprocess.run(['cargo', 'test', '--locked', '-p', 'horizon-client', '--lib',
                        'game::native_text_nbt::tests::vanilla_nbt_oracle', '--', '--ignored', '--exact'], check=True, cwd=ROOT, env=env)
    print(f'{len(CASES)} NBT acceptance, change_page and payload cases matched vanilla {lab.VERSION}')


if __name__ == '__main__':
    main()

