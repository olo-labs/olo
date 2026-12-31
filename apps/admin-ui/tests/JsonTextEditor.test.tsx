// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
import {afterEach,expect,it,vi} from 'vitest';
import {cleanup,fireEvent,render,screen} from '@testing-library/react';
import {JsonTextEditor} from '../src/JsonTextEditor';

afterEach(cleanup);
it('keeps invalid text out of the profile and explicitly applies valid sub JSON',()=>{
  const apply=vi.fn();render(<JsonTextEditor label="Agent JSON" value={{prompt:'old'}} apply={apply}/>);
  fireEvent.change(screen.getByLabelText('Agent JSON'),{target:{value:'{"prompt":'}});
  fireEvent.click(screen.getByRole('button',{name:'Apply Agent JSON to draft'}));
  expect(apply).not.toHaveBeenCalled();expect(screen.getByRole('alert')).toBeTruthy();
  fireEvent.change(screen.getByLabelText('Agent JSON'),{target:{value:'{"prompt":"new"}'}});
  fireEvent.click(screen.getByRole('button',{name:'Apply Agent JSON to draft'}));
  expect(apply).toHaveBeenCalledWith({prompt:'new'});
});
it('refuses a stale buffer until the current shared draft is reloaded',()=>{
  const apply=vi.fn();const view=render(<JsonTextEditor label="JSON" value={{prompt:'old'}} apply={apply}/>);
  fireEvent.change(screen.getByLabelText('JSON'),{target:{value:'{"prompt":"local"}'}});
  view.rerender(<JsonTextEditor label="JSON" value={{prompt:'remote'}} apply={apply}/>);
  expect((screen.getByRole('button',{name:'Apply JSON to draft'}) as HTMLButtonElement).disabled).toBe(true);
  fireEvent.click(screen.getByRole('button',{name:'Reload JSON'}));
  expect((screen.getByLabelText('JSON') as HTMLTextAreaElement).value).toContain('remote');
});

function linkedError(field:HTMLElement){
  const id=field.getAttribute('aria-describedby');
  expect(id).toBeTruthy();
  const error=document.getElementById(id!);
  expect(error).not.toBeNull();
  expect(error?.getAttribute('role')).toBe('alert');
  return error!;
}
it.each(['Apply Agent JSON to draft','Format Agent JSON'])('associates the validation message after %s',action=>{
  const apply=vi.fn();render(<JsonTextEditor label="Agent JSON" value={{}} apply={apply}/>);
  const field=screen.getByLabelText('Agent JSON');
  fireEvent.change(field,{target:{value:'{'}});
  fireEvent.click(screen.getByRole('button',{name:action}));
  expect(field.getAttribute('aria-invalid')).toBe('true');
  expect(linkedError(field)).toBe(screen.getByRole('alert'));
  expect(apply).not.toHaveBeenCalled();
});
it('gives separate validation messages to two editors',()=>{
  const apply=vi.fn();render(<><JsonTextEditor label="Agent JSON" value={{}} apply={apply}/><JsonTextEditor label="Tool JSON" value={{}} apply={apply}/></>);
  const agent=screen.getByLabelText('Agent JSON'),tool=screen.getByLabelText('Tool JSON');
  fireEvent.change(agent,{target:{value:'{'}});
  fireEvent.click(screen.getByRole('button',{name:'Apply Agent JSON to draft'}));
  fireEvent.change(tool,{target:{value:'['}});
  fireEvent.click(screen.getByRole('button',{name:'Format Tool JSON'}));
  const agentError=linkedError(agent),toolError=linkedError(tool);
  expect(agentError.id).not.toBe(toolError.id);
  expect(agent.closest('section')?.contains(agentError)).toBe(true);
  expect(tool.closest('section')?.contains(toolError)).toBe(true);
  expect(apply).not.toHaveBeenCalled();
});
it('clears validation relationships when the input changes or is reloaded',()=>{
  const apply=vi.fn();render(<JsonTextEditor label="Agent JSON" value={{}} apply={apply}/>);
  const field=screen.getByLabelText('Agent JSON');
  fireEvent.change(field,{target:{value:'{'}});
  fireEvent.click(screen.getByRole('button',{name:'Apply Agent JSON to draft'}));
  const first=linkedError(field).id;
  fireEvent.change(field,{target:{value:'['}});
  expect(field.hasAttribute('aria-describedby')).toBe(false);
  expect(document.getElementById(first)).toBeNull();
  fireEvent.click(screen.getByRole('button',{name:'Format Agent JSON'}));
  const second=linkedError(field).id;
  fireEvent.click(screen.getByRole('button',{name:'Reload Agent JSON'}));
  expect(field.hasAttribute('aria-describedby')).toBe(false);
  expect(field.getAttribute('aria-invalid')).toBe('false');
  expect(document.getElementById(second)).toBeNull();
  expect(apply).not.toHaveBeenCalled();
});
it.each(['Apply Agent JSON to draft','Format Agent JSON'])('clears the relationship after a successful %s without another edit',action=>{
  const apply=vi.fn().mockImplementationOnce(()=>{throw Error('synthetic apply failure');});
  render(<JsonTextEditor label="Agent JSON" value={{}} apply={apply}/>);
  const field=screen.getByLabelText('Agent JSON');
  fireEvent.change(field,{target:{value:'{"prompt":"new"}'}});
  fireEvent.click(screen.getByRole('button',{name:'Apply Agent JSON to draft'}));
  const id=linkedError(field).id;
  fireEvent.click(screen.getByRole('button',{name:action}));
  expect(field.hasAttribute('aria-describedby')).toBe(false);
  expect(field.getAttribute('aria-invalid')).toBe('false');
  expect(document.getElementById(id)).toBeNull();
  expect(apply).toHaveBeenCalledTimes(action.startsWith('Apply')?2:1);
});
it('links only the validation alert when the buffer also becomes stale',()=>{
  const apply=vi.fn();const view=render(<JsonTextEditor label="JSON" value={{prompt:'old'}} apply={apply}/>);
  const field=screen.getByLabelText('JSON');
  fireEvent.change(field,{target:{value:'{'}});
  fireEvent.click(screen.getByRole('button',{name:'Apply JSON to draft'}));
  view.rerender(<JsonTextEditor label="JSON" value={{prompt:'remote'}} apply={apply}/>);
  const error=linkedError(field),stale=screen.getByText('The working draft changed. Reload it before applying this JSON.');
  expect(error).not.toBe(stale);
  expect((screen.getByRole('button',{name:'Apply JSON to draft'}) as HTMLButtonElement).disabled).toBe(true);
  fireEvent.click(screen.getByRole('button',{name:'Reload JSON'}));
  expect(field.hasAttribute('aria-describedby')).toBe(false);
  expect(document.getElementById(error.id)).toBeNull();
  expect(screen.queryByRole('alert')).toBeNull();
  expect(apply).not.toHaveBeenCalled();
});
