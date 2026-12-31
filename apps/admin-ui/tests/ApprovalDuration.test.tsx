// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
import {afterEach,describe,expect,it} from 'vitest';
import {cleanup,render,screen} from '@testing-library/react';
import {ApprovalDuration,defaultDuration} from '../src/ApprovalDuration';
afterEach(cleanup);
describe('ApprovalDuration',()=>{
  it('uses unique IDs for multiple approval duration components',()=>{
    const value=defaultDuration();
    const onChange=()=>{};
    const now=Date.now();
    render(<><ApprovalDuration value={value} onChange={onChange} now={now}/><ApprovalDuration value={value} onChange={onChange} now={now}/></>);
    const selects=screen.getAllByLabelText('Connection duration');
    const dateInputs=screen.getAllByLabelText('Allow connection until');
    expect(selects).toHaveLength(2);
    expect(dateInputs).toHaveLength(2);
    const ids=[
        ...selects.map(element=>element.id),
        ...dateInputs.map(element=>element.id),
    ];
    expect(new Set(ids).size).toBe(ids.length);
  });
});