// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
import {afterEach,expect,it,vi} from 'vitest';
import {cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react';
import {Table,ActionButton,StatusToggle} from '../src/Table';
afterEach(cleanup);
function rows(){return screen.getAllByRole('row').slice(1).map(row=>within(row).getByRole('rowheader').textContent);}
it('sorts headers in both directions with numeric values and retains selection by identity',()=>{
  render(<Table><caption>Test records</caption><thead><tr><th>Name</th><th>Revision</th><th>Actions</th></tr></thead><tbody>{[{id:'z',name:'Zulu',revision:2},{id:'a',name:'Alpha',revision:10}].map(row=><tr key={row.id}><th scope="row">{row.name}</th><td data-sort-value={row.revision}>{row.revision}</td><td><ActionButton icon="edit" label={`Edit ${row.name}`}/></td></tr>)}</tbody></Table>);
  fireEvent.click(screen.getByRole('checkbox',{name:'Select Zulu'}));
  fireEvent.click(screen.getByRole('button',{name:'Sort by Name'}));expect(rows()).toEqual(['Alpha','Zulu']);expect((screen.getByRole('checkbox',{name:'Select Zulu'}) as HTMLInputElement).checked).toBe(true);
  expect(screen.getByRole('columnheader',{name:'Name'}).getAttribute('aria-sort')).toBe('ascending');
  fireEvent.click(screen.getByRole('button',{name:'Sort by Name'}));expect(rows()).toEqual(['Zulu','Alpha']);
  fireEvent.click(screen.getByRole('button',{name:'Sort by Revision'}));expect(rows()).toEqual(['Zulu','Alpha']);
  expect((screen.getByRole('checkbox',{name:'Select all rows on this page'}) as HTMLInputElement).indeterminate).toBe(true);
  fireEvent.click(screen.getByRole('checkbox',{name:'Select all rows on this page'}));expect(screen.getByText('2 selected on this page')).toBeTruthy();
  fireEvent.click(screen.getByRole('button',{name:'Clear selection'}));expect(screen.getByText('0 selected on this page')).toBeTruthy();
  expect(screen.queryByRole('button',{name:'Sort by Actions'})).toBeNull();expect(screen.getByRole('button',{name:'Edit Zulu'}).title).toBe('Edit Zulu');
});
it('drops selections when the displayed page changes',()=>{
  const table=(id:string)=><Table><thead><tr><th>Name</th></tr></thead><tbody><tr key={id}><th scope="row">{id}</th></tr></tbody></Table>;
  const view=render(table('first'));fireEvent.click(screen.getByRole('checkbox',{name:'Select first'}));view.rerender(table('second'));expect(screen.getByText('0 selected on this page')).toBeTruthy();
});
it('exposes current enablement through an accessible switch',()=>{
  const change=vi.fn();const view=render(<StatusToggle enabled label="record" onClick={change}/>);const toggle=screen.getByRole('switch',{name:'Disable record'});expect(toggle.getAttribute('aria-checked')).toBe('true');fireEvent.click(toggle);expect(change).toHaveBeenCalledOnce();view.rerender(<StatusToggle enabled={false} label="record" onClick={change}/>);expect(screen.getByRole('switch',{name:'Enable record'}).getAttribute('aria-checked')).toBe('false');
});
it('sorts, exports, and clears selection without submitting an enclosing form',async()=>{
  const submit=vi.fn();
  const url='blob:table-test';
  const create=vi.spyOn(URL,'createObjectURL').mockReturnValue(url);
  const revoke=vi.spyOn(URL,'revokeObjectURL').mockImplementation(()=>{});
  const downloads:{href:string;name:string}[]=[];
  const download=vi.spyOn(HTMLAnchorElement.prototype,'click').mockImplementation(function(this:HTMLAnchorElement){
    downloads.push({href:this.href,name:this.download});
  });
  try{
    render(<form onSubmit={event=>{
      event.preventDefault();
      submit((event.nativeEvent as SubmitEvent).submitter?.textContent);
    }}>
      <Table><thead><tr><th>Name</th></tr></thead><tbody>
        <tr key="z"><th scope="row">Zulu</th></tr>
        <tr key="a"><th scope="row">Alpha</th></tr>
      </tbody></Table>
      <button type="submit">Save</button>
    </form>);
    const sort=screen.getByRole<HTMLButtonElement>('button',{name:'Sort by Name'});
    const exportSelected=screen.getByRole<HTMLButtonElement>('button',{name:'Export selected'});
    expect(exportSelected.disabled).toBe(true);
    fireEvent.click(sort);
    expect(rows()).toEqual(['Alpha','Zulu']);

    const alpha=screen.getByRole<HTMLInputElement>('checkbox',{name:'Select Alpha'});
    fireEvent.click(alpha);
    fireEvent.click(exportSelected);
    expect(create).toHaveBeenCalledOnce();
    const csv=create.mock.calls[0][0];
    if(!(csv instanceof Blob))throw new TypeError('Expected a CSV Blob');
    expect(await csv.text()).toBe('"Name"\r\n"Alpha"');
    expect(downloads).toEqual([{href:url,name:'selected-rows.csv'}]);
    await waitFor(()=>expect(revoke).toHaveBeenCalledWith(url));

    const clear=screen.getByRole<HTMLButtonElement>('button',{name:'Clear selection'});
    const utilityTypes=[sort.type,exportSelected.type,clear.type];
    fireEvent.click(clear);
    expect(alpha.checked).toBe(false);
    expect(exportSelected.disabled).toBe(true);
    expect(submit.mock.calls.flat()).toEqual([]);
    expect(utilityTypes).toEqual(['button','button','button']);

    fireEvent.click(screen.getByRole('button',{name:'Save'}));
    expect(submit.mock.calls.flat()).toEqual(['Save']);
  }finally{
    create.mockRestore();
    revoke.mockRestore();
    download.mockRestore();
  }
});

it('exports only selected rows in their displayed order',async()=>{
  const url='blob:table-order';
  const create=vi.spyOn(URL,'createObjectURL').mockReturnValue(url);
  const revoke=vi.spyOn(URL,'revokeObjectURL').mockImplementation(()=>{});
  const download=vi.spyOn(HTMLAnchorElement.prototype,'click').mockImplementation(()=>{});
  const header='"Name","Note"';
  const zulu='"Zulu","a, ""quoted"""';
  const alpha=`"Alpha","'=1+1"`;
  const echo='"Echo","plain"';
  try{
    render(<Table><thead><tr><th>Name</th><th>Note</th></tr></thead><tbody>
      <tr key="z"><th scope="row">Zulu</th><td>a, "quoted"</td></tr>
      <tr key="a"><th scope="row">Alpha</th><td>=1+1</td></tr>
      <tr key="e"><th scope="row">Echo</th><td>plain</td></tr>
      <tr key="b"><th scope="row">Bravo</th><td>unselected</td></tr>
    </tbody></Table>);
    const sort=screen.getByRole('button',{name:'Sort by Name'});
    const exportSelected=screen.getByRole('button',{name:'Export selected'});
    const csv=async()=>{
      create.mockClear();
      revoke.mockClear();
      fireEvent.click(exportSelected);
      expect(create).toHaveBeenCalledOnce();
      await waitFor(()=>expect(revoke).toHaveBeenCalledWith(url));
      const blob=create.mock.calls[0][0];
      if(!(blob instanceof Blob))throw new TypeError('Expected a CSV Blob');
      return blob.text();
    };
    for(const name of ['Echo','Zulu','Alpha'])fireEvent.click(screen.getByRole('checkbox',{name:'Select '+name}));
    expect(rows()).toEqual(['Zulu','Alpha','Echo','Bravo']);
    expect(await csv()).toBe([header,zulu,alpha,echo].join('\r\n'));

    fireEvent.click(sort);
    expect(rows()).toEqual(['Alpha','Bravo','Echo','Zulu']);
    expect(await csv(),'ascending export should follow the visible selected rows').toBe([header,alpha,echo,zulu].join('\r\n'));

    fireEvent.click(sort);
    expect(rows()).toEqual(['Zulu','Echo','Bravo','Alpha']);
    expect(await csv()).toBe([header,zulu,echo,alpha].join('\r\n'));
  }finally{
    create.mockRestore();
    revoke.mockRestore();
    download.mockRestore();
  }
});
